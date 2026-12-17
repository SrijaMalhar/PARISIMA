"""Differential test: PARISIMA's engine against the independent second count.

    python test_oracle.py

Five properties, over every gold case file PARISIMA ships. The disagreements
between `reckoner.py` and `oracle.py` are a known, named set, recorded in
results/oracle_diff.json and explained in results/oracle_diff.md; this test
pins that set, so a later change to either engine that adds a disagreement,
removes one or moves a date in one fails here instead of passing quietly.

  O1  the two counts agree on status on every case file
  O2  the ids where they differ are exactly the recorded set, with the same
      two last days and the same two verdicts
  O3  every disagreement has a named cause; none is unexplained
  O4  a gold case file with no excluded stretch (s.12(2), s.14) is counted
      identically by both, so a disagreement cannot appear in the rest of the
      gold unnoticed. That is a fact about the gold and not about the Act:
      results/exhaustive.md sweeps a bounded space of case files and finds a
      fourth cause the gold does not contain
  O5  the reader's measured score is the same under either engine, so no
      published number depends on which count is used

Exit code 1 if any property fails.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from oracle import count                                # noqa: E402
from reckoner import reckon                             # noqa: E402
from score import parse_json                            # noqa: E402
from guard import check                                 # noqa: E402

rows = lambda p: [json.loads(l) for l in open(ROOT / p, encoding="utf-8") if l.strip()]
# the same corpora and names as eval/oracle_diff.py: an id can appear in two of
# them (PARISIMA-Bench 299 is drawn from the 3,000), so a case is keyed by both
PATHS = [("the 3,000 gold case files", "data/gold_cases_3000.jsonl"),
         ("the Hard-set gold case files", "data/gold_hard.jsonl"),
         ("PARISIMA-Bench 299", "benchmark/parisima_bench_299.jsonl"),
         ("the date-shifted 299", "benchmark/parisima_bench_shifted_299.jsonl")]
STRETCH = {"prior_proceeding_wrong_court", "certified_copy_applied"}
NAMED = {"excluded twice", "floor not re-applied", "floor applied before the exclusion", "outside the run"}

recorded = json.loads((ROOT / "results/oracle_diff.json").read_text(encoding="utf-8"))
known = {(c["corpus"], c["id"]): c for c in recorded["cases"]}
fails, checks = [], {k: 0 for k in ("O1", "O2", "O3", "O4", "O5")}
seen = set()

for corpus, path in PATHS:
    for x in rows(path):
        c = x["case"]
        o, r = count(c), reckon(c).to_dict()
        checks["O1"] += 1
        if o["status"] != r["status"]:
            fails.append(f"O1 {x['id']}: status {o['status']} against {r['status']}")
            continue
        if o["status"] != "decided":
            continue
        same = o["last_day"] == r["last_day"] and o["verdict"] == r["verdict"]
        if not same:
            seen.add((corpus, x["id"]))
            checks["O2"] += 1
            k = known.get((corpus, x["id"]))
            if k is None:
                fails.append(f"O2 {x['id']}: a new disagreement, {r['last_day']} against {o['last_day']}")
            elif (k["reckoner_last_day"], k["oracle_last_day"], k["reckoner_verdict"], k["oracle_verdict"]) != \
                    (r["last_day"], o["last_day"], r["verdict"], o["verdict"]):
                fails.append(f"O2 {x['id']}: the recorded disagreement moved")
            else:
                checks["O3"] += 1
                if k["family"] not in NAMED:
                    fails.append(f"O3 {x['id']}: cause {k['family']!r} is not one of the named ones")
        if not any(e["type"] in STRETCH for e in (c.get("events") or [])):
            checks["O4"] += 1
            if not same:
                fails.append(f"O4 {x['id']}: differs with no excluded stretch in the case file")

for corpus, i in set(known) - seen:
    fails.append(f"O2 {i} in {corpus}: a recorded disagreement has gone; re-run eval/oracle_diff.py")

# O5: swap the engine on both sides of the score and see whether it moves.
test = rows("data/test_299.jsonl")
gold = {g["id"]: g for g in rows("data/gold_cases_3000.jsonl")}
for who, p in (("released", "results/candidates/answers_parisima-1927_bench299.json"),
               ("4-bit GGUF", "results/gguf/answers_parisima-1927-q4_bench299.json"),
               ("untrained base", "results/gguf/answers_base-4b-fair_bench299.json")):
    a = json.loads((ROOT / p).read_text(encoding="utf-8"))
    got = {}
    for engine_name, engine in (("reckoner", lambda c: reckon(c).to_dict()), ("oracle", count)):
        exact = given = right = 0
        for r in test:
            want = engine(gold[r["id"]]["case"])
            o = parse_json(a[r["id"]]["answer"])
            res = engine(o) if o is not None else {"status": "invalid", "last_day": None, "verdict": None}
            ok = (res.get("verdict") == "ask" or res.get("status") == "ask") if want["status"] == "ask" \
                else res.get("last_day") == want.get("last_day")
            exact += bool(ok)
            if o is not None and res.get("status") == "decided" and res.get("last_day") \
                    and res.get("verdict") not in (None, "ask") and check(o, r["story"])["ok"]:
                given += 1; right += bool(ok)
        got[engine_name] = (exact, given, right)
    checks["O5"] += 1
    if got["reckoner"] != got["oracle"]:
        fails.append(f"O5 {who}: {got['reckoner']} under the Reckoner, {got['oracle']} under the Oracle")

print(f"O1 status agrees            {checks['O1']:>5} case files")
print(f"O2 the known disagreements  {checks['O2']:>5} pinned, {len(known)} recorded")
print(f"O3 every cause named        {checks['O3']:>5}")
print(f"O4 confined to exclusions   {checks['O4']:>5} case files with no excluded stretch")
print(f"O5 the score is the same    {checks['O5']:>5} systems re-scored under both engines")
if fails:
    print("\n" + "\n".join(fails[:40]))
    print(f"\n{len(fails)} failure(s).")
    sys.exit(1)
print("\n5 of 5 differential properties hold.")
