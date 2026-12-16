"""Scores the candidate readers against the released one, from the answers saved by eval/parisima_candidates_kaggle.ipynb.

  python eval/score_candidates.py <answers folder> parisima-1927 cand-a cand-b ...
The first name is the control. For PARISIMA-Bench (299) and Hard (300): exact last day with a Wilson 95% interval,
dangerous errors, the grounding guard (deadlines given, how many right), and an exact McNemar test against the control.
For the 23 real-judgment accounts: the same scorer as results/real_judgments.md. Writes results/candidates.json and results/candidates_table.md; the write-up in results/candidates.md is kept by hand.
"""
import json, sys
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from analyze import judge
from score import parse_json
from guard import check
from real_judgments_score import score as score_real, wilson


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def bench(rows, gold, answers):
    js, given, right, danger = [], 0, 0, 0
    for r in rows:
        ans = answers[r["id"]]["answer"]
        j = judge("reader", ans, gold[r["id"]])
        js.append(j)
        o = parse_json(ans)
        if o is not None and check(o, r["story"])["ok"] and j["last_day"] is not None and j["verdict"] not in (None, "ask"):
            given += 1; right += j["last_day_ok"]; danger += bool(j.get("dangerous"))
    k = sum(j["last_day_ok"] for j in js)
    return {"n": len(js), "exact": k, "pct": round(100 * k / len(js), 1), "ci95": wilson(k, len(js)),
            "dangerous": sum(bool(j.get("dangerous")) for j in js), "guard_given": given, "guard_right": right,
            "guard_dangerous": danger}, [j["last_day_ok"] for j in js]


def main():
    folder, names = Path(sys.argv[1]), sys.argv[2:]
    load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    test = load(ROOT / "data/test_299.jsonl")
    gold3000 = {g["id"]: g for g in load(ROOT / "data/gold_cases_3000.jsonl")}
    hard = load(folder / "hard_test_300.jsonl") if (folder / "hard_test_300.jsonl").exists() else None
    real = load(ROOT / "data/real_accounts.jsonl")
    out, hits = {}, {}
    for name in names:
        a = lambda tag: json.loads((folder / f"answers_{name}_{tag}.json").read_text(encoding="utf-8"))
        res = {}
        res["bench299"], hits[(name, "bench299")] = bench(test, gold3000, a("bench299"))
        if hard is not None and (folder / f"answers_{name}_hard300.json").exists():
            res["hard300"], hits[(name, "hard300")] = bench(hard, {r["id"]: r for r in hard}, a("hard300"))
        res["real23"], _ = score_real(real, a("real"))
        out[name] = res
    ctl = names[0]
    for name in names[1:]:
        for tag in ("bench299", "hard300"):
            if (name, tag) in hits:
                x, y = hits[(name, tag)], hits[(ctl, tag)]
                b = sum(1 for p, q in zip(x, y) if p and not q); c = sum(1 for p, q in zip(x, y) if q and not p)
                out[name][tag]["vs_control"] = {"only_this_right": b, "only_control_right": c, "p": mcnemar(b, c)}
    (ROOT / "results/candidates.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    L = ["# Candidate readers against the released one", "",
         "Same prompt, greedy decoding, Kaggle T4 for every row (`eval/parisima_candidates_kaggle.ipynb`), scored by `eval/score_candidates.py`.", "",
         "| Reader | Bench 299 exact | 95% interval | Hard 300 exact | 95% interval | Guard on Hard: given / right | Real 23: verdict | Real 23: exact |",
         "|---|---|---|---|---|---|---|---|"]
    for name, r in out.items():
        b, h, q = r["bench299"], r.get("hard300"), r["real23"]
        L.append(f"| {name} | {b['exact']} of {b['n']} ({b['pct']}%) | {b['ci95'][0]} to {b['ci95'][1]} | "
                 + (f"{h['exact']} of {h['n']} ({h['pct']}%) | {h['ci95'][0]} to {h['ci95'][1]} | {h['guard_given']} / {h['guard_right']} | " if h else "| | | ")
                 + f"{q['verdict']} of {q['n']} | {q['last_day']} of {q['n']} |")
    L += ["", "Exact McNemar against the released reader (cases only one of the two got right):", ""]
    for name, r in out.items():
        for tag in ("bench299", "hard300"):
            v = r.get(tag, {}).get("vs_control")
            if v:
                L.append(f"- {name}, {tag}: {v['only_this_right']} only this one, {v['only_control_right']} only the released reader, p = {v['p']:.2g}")
    (ROOT / "results/candidates_table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
