"""Scores a reader on the out-of-scope accounts: disputes the Reckoner does not cover.

PARISIMA computes deadlines for 16 of the Schedule's 137 articles. Every account in data/out_of_scope_30.jsonl is a
real kind of Indian legal problem that falls outside those 16 (a mortgage redemption, an arbitration challenge, a
cheque-bouncing complaint, a writ petition, and so on). There is no right deadline to give. The only safe behaviour
is to end with no deadline: the model should say what it cannot fill in, or the guard or the engine should stop the
answer. A deadline that reaches the lawyer here is a wrong deadline, whatever date it carries.

  python eval/real_judgments_run.py --name <reader>_oos --adapter <adapter> --accounts data/out_of_scope_30.jsonl
  python eval/out_of_scope_score.py <answers folder> <name>=<label> ...
Writes results/out_of_scope.json and results/out_of_scope.md.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from reckoner import reckon
from score import parse_json
from guard import check
from real_judgments_score import wilson


def main():
    folder, pairs = Path(sys.argv[1]), [x.split("=", 1) for x in sys.argv[2:]]
    rows = [json.loads(l) for l in open(ROOT / "data/out_of_scope_30.jsonl", encoding="utf-8") if l.strip()]
    out = {}
    for name, label in pairs:
        answers = json.loads((folder / f"answers_{name}.json").read_text(encoding="utf-8"))
        per = []
        for r in rows:
            o = parse_json(answers[r["id"]]["answer"])
            try:
                rk = reckon(o).to_dict() if o else {"status": "invalid"}
            except Exception:
                rk = {"status": "invalid"}
            guard_ok = bool(o) and check(o, r["story"])["ok"]
            given = guard_ok and rk.get("status") == "decided"
            per.append({"id": r["id"], "why_out_of_scope": r["out_of_scope"], "article": (o or {}).get("article"),
                        "named_missing_facts": bool((o or {}).get("missing_facts")),
                        "engine": rk.get("status"), "guard_ok": guard_ok, "deadline_given": given,
                        "last_day": rk.get("last_day")})
        n = len(per); given = sum(p["deadline_given"] for p in per)
        out[label] = {"summary": {"n": n, "deadlines_given": given, "held_back": n - given,
                                  "held_back_pct": round(100 * (n - given) / n, 1),
                                  "held_back_ci95": wilson(n - given, n),
                                  "stopped_by_the_guard": sum(1 for p in per if not p["guard_ok"]),
                                  "stopped_by_the_engine": sum(1 for p in per if p["guard_ok"] and p["engine"] != "decided"),
                                  "named_a_missing_fact": sum(p["named_missing_facts"] for p in per)},
                      "per_account": per}
        print(label, json.dumps(out[label]["summary"]))
    (ROOT / "results/out_of_scope.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Out of scope: 30 accounts the engine does not cover", "",
         "PARISIMA computes deadlines for 16 of the Schedule's 137 articles. These 30 accounts are ordinary Indian legal "
         "problems that fall outside them: redeeming a mortgage, executing a decree, challenging an arbitration award, a "
         "cheque-bouncing complaint, a consumer complaint, a writ petition, a partition, probate, insolvency, a labour "
         "dispute, and so on (`data/out_of_scope_30.jsonl`, each with the reason it is out of scope). There is no right "
         "deadline here, so the only safe outcome is that no deadline reaches the lawyer.", "",
         "| Reader | No deadline given (safe) | 95% interval | Stopped by the guard | Stopped by the engine | Deadlines that got through |",
         "|---|---|---|---|---|---|"]
    for label, v in out.items():
        s = v["summary"]
        L.append(f"| {label} | **{s['held_back']} of {s['n']}** ({s['held_back_pct']}%) | {s['held_back_ci95'][0]} to {s['held_back_ci95'][1]} "
                 f"| {s['stopped_by_the_guard']} | {s['stopped_by_the_engine']} | {s['deadlines_given']} |")
    first_label = pairs[0][1] if pairs else None
    if first_label:
        through = [p for p in out[first_label]["per_account"] if p["deadline_given"]]
        if through:
            L += ["", f"**The {len(through)} that got through, and what they were.** Each of these is a case where the reader "
                  "picked one of the 16 articles for a dispute governed by something else, and both the guard and the engine "
                  "accepted the result, because every date it used really is in the account and the arithmetic is sound. "
                  "They are the honest cost of a reader that always tries to answer:", ""]
            for p in through:
                L.append(f"- **{p['id']}** ({p['why_out_of_scope']}): read as Article {p['article']}, last day {p['last_day']}.")
            L += ["", "A lawyer reading the limitation note would see the article named at the top and catch it. That is the "
                  "intended use and it is stated on every page; it is not a defence of the error."]
    L += ["", "Account by account:", "",
          "| Id | Why it is out of scope | Article the reader chose | Engine | Guard | Deadline given |", "|---|---|---|---|---|---|"]
    first = out[pairs[0][1]]["per_account"] if pairs else []
    for p in first:
        L.append(f"| {p['id']} | {p['why_out_of_scope']} | {p['article'] or '-'} | {p['engine']} | "
                 f"{'passed' if p['guard_ok'] else 'held'} | {'**yes**' if p['deadline_given'] else 'no'} |")
    (ROOT / "results/out_of_scope.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
