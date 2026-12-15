"""Score every reader run on the real-judgment accounts with one scorer.

For each account the gold answer is what the court decided, and the exact last day the Reckoner computes from the
court's own facts (data/real_cases_v1.json reaches the court's verdict in 26 of 26). A model is scored on:
  verdict    the Reckoner's verdict from the model's case file equals the court's verdict
  last_day   the Reckoner's last day from the model's case file equals the gold last day
  article    the model chose the gold article
  guard      the grounding guard accepted the case file; a deadline is "given" only then
  wrong_given / dangerous_given   a deadline that reached the lawyer and was wrong / gave more time than the law

  python eval/real_judgments_score.py        -> results/real_judgments.json and results/real_judgments.md
"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from reckoner import reckon
from guard import check
from score import parse_json

NAMES = {"base-4b": "Qwen3.5-4B base (untrained)", "parisima-1390": "PARISIMA 4B, verified 1,390",
         "parisima-1927": "PARISIMA 4B, verified 1,927 (recommended)", "parisima-1927-q4": "PARISIMA 4B, 1,927, 4-bit GGUF on CPU",
         "ablation-adaptive-data": "Ablation: trained on Adaptive Data rewrites"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, round(100 * (c - h) / d, 1)), min(100.0, round(100 * (c + h) / d, 1))


def outcome(case):
    try:
        r = reckon(case).to_dict()
        return r["status"], r.get("verdict"), r.get("last_day")
    except Exception:
        return "invalid", None, None


def norm(a):
    return str(a or "").replace(" ", "").lower()


def score(rows, answers):
    per = []
    for r in rows:
        ans = answers.get(r["id"], {}).get("answer", "")
        p = parse_json(ans)
        st, v, ld = outcome(p) if p else ("invalid", None, None)
        g = r["label"]
        guard_ok = bool(p) and check(p, r["story"])["ok"]
        given = guard_ok and st == "decided"
        verdict_ok = v == r["court_verdict"]
        ld_ok = st == "decided" and ld == g["last_day"]
        dangerous = st == "decided" and ((ld or "") > g["last_day"] or (v == "in_time" and r["court_verdict"] == "late"))
        per.append({"id": r["id"], "name": r["name"], "court": r["court"], "court_verdict": r["court_verdict"],
                     "gold_last_day": g["last_day"], "model_status": st, "model_verdict": v, "model_last_day": ld,
                     "model_article": (p or {}).get("article"), "gold_article": r["case"]["article"],
                     "json": p is not None, "verdict_ok": verdict_ok, "last_day_ok": ld_ok,
                     "article_ok": norm((p or {}).get("article")) == norm(r["case"]["article"]),
                     "guard_ok": guard_ok, "given": given, "wrong_given": given and not (verdict_ok and ld_ok),
                     "dangerous": dangerous, "dangerous_given": given and dangerous,
                     "court_stated_last_day": r.get("court_last_day"),
                     "start_date_ok": ((p or {}).get("start_event") or {}).get("date") == r["case"]["start_event"]["date"],
                     "filing_date_ok": (p or {}).get("filing_date") == r["case"]["filing_date"],
                     "matches_court_last_day": bool(r.get("court_last_day")) and ld == r.get("court_last_day")})
    n = len(per)
    s = lambda k: sum(1 for x in per if x[k])
    summ = {"n": n, "valid_json": s("json"), "verdict": s("verdict_ok"), "verdict_ci95": wilson(s("verdict_ok"), n),
            "last_day": s("last_day_ok"), "last_day_ci95": wilson(s("last_day_ok"), n), "article": s("article_ok"),
            "dangerous": s("dangerous"), "start_date": s("start_date_ok"), "filing_date": s("filing_date_ok"), "guard_passed": s("guard_ok"), "deadlines_given": s("given"),
            "wrong_given": s("wrong_given"), "dangerous_given": s("dangerous_given"),
            "court_stated_last_day_n": sum(1 for x in per if x["court_stated_last_day"]),
            "matches_court_last_day": s("matches_court_last_day")}
    return summ, per


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/real_accounts.jsonl", encoding="utf-8") if l.strip()]
    out = {}
    for name in NAMES:
        f = ROOT / f"results/real_judgments/answers_{name}.json"
        if not f.exists():
            continue
        answers = json.loads(f.read_text(encoding="utf-8"))
        if len(answers) < len(rows):
            print(f"{name}: only {len(answers)} of {len(rows)} answered; skipped"); continue
        summ, per = score(rows, answers)
        summ["seconds_per_account"] = round(sum(a["seconds"] for a in answers.values()) / len(answers), 1)
        out[name] = {"summary": summ, "per_account": per}
        print(name, json.dumps(summ))
    (ROOT / "results/real_judgments.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    L = ["# Real judgments: the reader on 23 accounts written from real court cases", "",
         "Each account is a client's story written only from the facts of a Supreme Court of India, Delhi High Court or Delhi trial-court "
         "judgment (`data/real_accounts.jsonl`), in plain English, with dates that do not matter mixed in. "
         "Gold: the court's verdict, and the exact last day the Reckoner computes from the court's own facts (the Reckoner reaches the "
         "court's verdict in 26 of 26 judgments). Greedy decoding, the same prompt and scorer as every other table. "
         "Produced by `eval/real_judgments_run.py` and `eval/real_judgments_score.py`; every answer is in `results/real_judgments/`.", "",
         "| Model | Verdict agrees with the court | Exact last day | Right article | Deadlines the guard let through | Wrong ones let through | Dangerous ones let through |",
         "|---|---|---|---|---|---|---|"]
    for name, o in out.items():
        s = o["summary"]; n = s["n"]
        L.append(f"| {NAMES[name]} | **{s['verdict']} of {n}** ({100*s['verdict']/n:.1f}%, 95% CI {s['verdict_ci95'][0]} to {s['verdict_ci95'][1]}) "
                 f"| {s['last_day']} of {n} ({100*s['last_day']/n:.1f}%, CI {s['last_day_ci95'][0]} to {s['last_day_ci95'][1]}) "
                 f"| {s['article']} of {n} | {s['deadlines_given']} | {s['wrong_given']} | {s['dangerous_given']} |")
    L += ["", "Where each run was made: the untrained base, the 1,390 reader and the ablation on a Kaggle T4 GPU in "
          "[the real-judgments notebook](https://www.kaggle.com/code/srijamalhar/parisima-real-judgments-kaggle-models-weights), "
          "loading the weights from Kaggle Models; the 1,927 reader in bf16 on a 4-core CPU; the 4-bit GGUF with llama.cpp on the "
          "same CPU (`eval/gguf_eval.py`). The same notebook also ran the 1,927 reader on the T4: its answers match the CPU run on "
          "22 of 23 accounts and differ only in the article it chose for R23, with the same verdict, so every count above is unchanged "
          "except the right article (11 of 23 on the T4). The 4-bit GGUF was also run on Kaggle's CPU in "
          "[the offline notebook](https://www.kaggle.com/code/srijamalhar/parisima-offline-4-bit-reader-on-a-cpu) with a newer "
          "llama.cpp (release b13331; answers in `answers_parisima-1927-q4-kaggle-cpu.json`): 5 of 23 answers differ in some field, "
          "the verdict count is the same (10 of 23), the exact last day is 7 of 23 instead of 8 and the right article 10 instead of 9."]
    for name, o in out.items():
        L += ["", f"## {NAMES[name]}, account by account", "",
              "| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |", "|---|---|---|---|---|---|---|---|"]
        for x in o["per_account"]:
            L.append(f"| {x['id']} | {x['name']} | {x['court_verdict']} | {x['model_verdict'] or ('rejected by the engine' if x['model_status'] == 'invalid' else x['model_status'])} | {x['gold_last_day']} "
                     f"| {x['model_last_day'] or '-'} | {x['gold_article']} / {x['model_article'] or '-'} | {'passed' if x['guard_ok'] else 'asked the lawyer'} |")
    (ROOT / "results/real_judgments.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote results/real_judgments.md")


if __name__ == "__main__":
    main()
