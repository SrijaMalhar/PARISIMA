"""Combine the CPU head-to-head shards and compute the paired statistics.

  python eval/cpu_merge.py results/cpu/*.json

For each model: exact last day with a 95% Wilson interval, article, JSON, dangerous errors, invented deadlines on
"ask" cases, per-language accuracy with intervals, and what the grounding guard lets through. Base vs trained is
compared case by case with an exact McNemar test, and the trained reader is compared with the best hosted model on
the same case ids (results/baseline_percase_lastday.json). Writes results/cpu_headtohead.json and .md.
"""
import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval")]
from analyze import analyse            # noqa: E402
from guard import check                # noqa: E402
from reckoner import reckon            # noqa: E402
from score import parse_json, score_reader, summarise  # noqa: E402

LANGS = {"en": "English", "hi": "Hindi", "mr": "Marathi", "ta": "Tamil", "te": "Telugu", "kn": "Kannada", "bn": "Bengali"}


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * max(0, c - h), 1), round(100 * min(1, c + h), 1)]


def mcnemar_exact(b, c):
    """Two-sided exact McNemar p-value: b = only A right, c = only B right."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def guard_stats(texts, rows):
    given = right = dangerous = 0
    for t, r in zip(texts, rows):
        o = parse_json(t)
        if o is None:
            continue
        try:
            rk = reckon(o).to_dict()
        except Exception:
            continue
        if rk["status"] != "decided" or not check(o, r["story"])["ok"]:
            continue
        given += 1
        ok = r["label"]["status"] != "ask" and rk["last_day"] == r["label"]["last_day"]
        right += ok
        if not ok and r["label"]["status"] != "ask" and rk["last_day"] and r["label"]["last_day"]:
            dangerous += rk["last_day"] > r["label"]["last_day"]
    return {"deadlines_given": given, "right": right, "wrong": given - right, "dangerous_after_guard": dangerous,
            "right_when_given_%": round(100 * right / max(1, given), 1)}


def main(paths):
    rows = {r["id"]: r for r in (json.loads(l) for l in open(os.path.join(ROOT, "data", "test_299.jsonl"), encoding="utf-8"))}
    answers, meta = defaultdict(dict), {}
    for p in paths:
        d = json.load(open(p, encoding="utf-8"))
        answers[d["model"]].update({k: v["text"] for k, v in d["answers"].items()})
        meta[d["model"]] = {k: d.get(k) for k in ("repo", "file", "size_gb", "llama_cpp", "threads", "n_predict", "decoding")}
    common = sorted(set.intersection(*(set(a) for a in answers.values())))
    golds = [rows[i] for i in common]
    out = {"n_cases": len(common), "case_ids": common, "models": {}}
    correct = {}
    for m, ans in answers.items():
        texts = [ans[i] for i in common]
        res = [score_reader(t, g["case"], g["label"]) for t, g in zip(texts, golds)]
        s, a = summarise(res), analyse("reader", texts, golds)
        k = sum(x["last_day"] for x in res)
        correct[m] = [x["last_day"] for x in res]
        by = defaultdict(list)
        for x, g in zip(res, golds):
            by[g["lang"]].append(x["last_day"])
        out["models"][m] = {
            "meta": meta[m], "exact_last_day_%": s["last_day"], "exact_last_day_ci95": wilson(k, len(common)),
            "article_%": s["article"], "json_%": s["json"], "verdict_%": s["verdict"],
            "dangerous_errors": a["dangerous_errors"], "invented_deadline_on_ask": a["invented_deadline_on_ask_cases"],
            "asked_correctly": f"{a['asked_correctly']}/{a['ask_cases']}", "error_causes": a["error_causes"],
            "by_language": {LANGS.get(l, l): {"n": len(v), "exact_%": round(100 * sum(v) / len(v), 1), "ci95": wilson(sum(v), len(v))}
                            for l, v in sorted(by.items())},
            "after_guard": guard_stats(texts, golds),
        }
    if "base" in correct and "trained" in correct:
        b = sum(t and not s for s, t in zip(correct["base"], correct["trained"]))
        c = sum(s and not t for s, t in zip(correct["base"], correct["trained"]))
        out["trained_vs_base"] = {"only_trained_right": b, "only_base_right": c, "mcnemar_exact_p": mcnemar_exact(b, c),
                                  "gain_points": round(out["models"]["trained"]["exact_last_day_%"] - out["models"]["base"]["exact_last_day_%"], 1)}
    pc = json.load(open(os.path.join(ROOT, "results/baseline_percase_lastday.json")))
    idx = {i: n for n, i in enumerate(pc["ids"])}
    hosted = {}
    for name, flags in pc["last_day_correct"].items():
        v = [flags[idx[i]] == "1" for i in common if i in idx]
        hosted[name] = round(100 * sum(v) / len(v), 1)
    best = max(hosted, key=hosted.get)
    out["best_hosted_same_cases"] = {"model": best, "exact_last_day_%": hosted[best]}
    if "trained" in correct:
        h = [pc["last_day_correct"][best][idx[i]] == "1" for i in common]
        b = sum(t and not x for x, t in zip(h, correct["trained"]))
        c = sum(x and not t for x, t in zip(h, correct["trained"]))
        out["trained_vs_best_hosted"] = {"only_trained_right": b, "only_hosted_right": c, "mcnemar_exact_p": mcnemar_exact(b, c)}
    out["hosted_same_cases"] = dict(sorted(hosted.items(), key=lambda x: -x[1]))
    json.dump(out, open(os.path.join(ROOT, "results/cpu_headtohead.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k not in ("case_ids", "hosted_same_cases")}, indent=1, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main(sys.argv[1:])
