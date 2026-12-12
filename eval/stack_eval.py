"""Score the Adaption self-improving stack against its own base model on the 299 PARISIMA-Bench cases.

  python eval/stack_eval.py results/stack_answers_299.json

The answers file maps model -> case id -> {"txt": raw model output, ...}. Both models got the exact reader prompt
(prompts.READER_INSTRUCTIONS + the account) through Adaption's /responses endpoint with low reasoning effort:

  deepseek-v4-flash            the hosted base model
  stack/deepseek-v4-flash-1    the same model inside an Adaption self-improving stack, with the 1,390 verified
                               training rows indexed for retrieval (RAG)

Every answer goes through the same Reckoner, scorer, dangerous-error analysis and grounding guard as everything
else in the repo. Writes results/stack_eval.json.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval")]
from analyze import analyse            # noqa: E402
from cpu_merge import guard_stats, mcnemar_exact, wilson  # noqa: E402
from score import score_reader, summarise  # noqa: E402


def main(path):
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "test_299.jsonl"), encoding="utf-8")]
    ans = json.load(open(path, encoding="utf-8"))
    out, correct = {"n_cases": len(rows), "models": {}}, {}
    for m, by in ans.items():
        texts = [(by.get(r["id"]) or {}).get("txt", "") for r in rows]
        res = [score_reader(t, r["case"], r["label"]) for t, r in zip(texts, rows)]
        s, a = summarise(res), analyse("reader", texts, rows)
        k = sum(x["last_day"] for x in res)
        correct[m] = [x["last_day"] for x in res]
        out["models"][m] = {"answered": sum(bool(t) for t in texts), "exact_last_day_%": s["last_day"],
                            "exact_last_day_ci95": wilson(k, len(rows)), "article_%": s["article"], "json_%": s["json"],
                            "dangerous_errors": a["dangerous_errors"], "invented_deadline_on_ask": a["invented_deadline_on_ask_cases"],
                            "asked_correctly": f"{a['asked_correctly']}/{a['ask_cases']}", "by_language": a["exact_last_day_by_lang"],
                            "after_guard": guard_stats(texts, rows)}
    if {"stack/deepseek-v4-flash-1", "deepseek-v4-flash"} <= set(correct):
        s_, b_ = correct["stack/deepseek-v4-flash-1"], correct["deepseek-v4-flash"]
        b = sum(x and not y for x, y in zip(s_, b_))
        c = sum(y and not x for x, y in zip(s_, b_))
        out["stack_vs_base"] = {"only_stack_right": b, "only_base_right": c, "mcnemar_exact_p": mcnemar_exact(b, c)}
    json.dump(out, open(os.path.join(ROOT, "results", "stack_eval.json"), "w"), indent=1)
    print(json.dumps(out, indent=1)[:4000])


if __name__ == "__main__":
    main(sys.argv[1])
