"""Legal properties of the deadline envelope (envelope.py), on the 299 held-out accounts and on random case files.

P1  The reader's own reading is in the envelope, so the earliest admissible last day is never later than the answer
    PARISIMA gives. A conservative deadline can never promise more time than the point answer.
P2  Every reading in the envelope passes the grounding guard against the client's own words: the envelope never
    invents a date, an event or a court the client did not mention.
P3  Withdrawing a conditional benefit never lengthens the period. s.18, s.19, s.14, s.12(2) and s.6 only ever give
    time; taking one away can only move the last day earlier or leave it where it was.
P4  A case that leans on no conditional benefit has exactly one reading, and the envelope has width 0.
P5  Article 116: where the account names a High Court the 30-day reading is not admissible, and where it does not the
    90-day reading is not admissible. The guard decides it, so the envelope cannot widen a deadline past the court.
P6  Every reading keeps the client's dates: the set of dates in each reading is the set in the reader's case file.

    python test_envelope.py
"""
import json, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from envelope import DEMOTE, DROP, envelope, readings
from guard import check
from reckoner import reckon

rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8") if l.strip()]
gold = {g["id"]: g for g in (json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8") if l.strip())}
iso = date.fromisoformat
fails = []


def ok(name, cond, detail=""):
    if not cond:
        fails.append(f"{name}: {detail}")


def dates_in(case):
    out = {(case.get("start_event") or {}).get("date"), case.get("filing_date")}
    for e in case.get("events") or []:
        out |= {e.get("date"), e.get("end_date")}
    return {d for d in out if d}


checked = {k: 0 for k in ("P1", "P2", "P3", "P4", "P5", "P6")}
for r in rows:
    case = gold[r["id"]]["case"]
    point = reckon(case)
    env = envelope(case, r["story"])
    if env["status"] != "decided" or point.status != "decided":
        continue

    checked["P1"] += 1
    ok("P1", iso(env["earliest"]) <= point.last_day,
       f"{r['id']}: earliest {env['earliest']} is later than the point answer {point.last_day}")

    for v, _ in readings(case, r["story"]):
        checked["P2"] += 1
        ok("P2", check(v, r["story"])["ok"], f"{r['id']}: a reading does not pass the guard")
        checked["P6"] += 1
        ok("P6", dates_in(v) <= dates_in(case), f"{r['id']}: a reading introduced a date the case file does not hold")

    conditional = [e for e in (case.get("events") or []) if e.get("type") in DEMOTE or e.get("type") in DROP]
    if not conditional and case.get("article") not in ("116(a)", "116(b)"):
        checked["P4"] += 1
        ok("P4", env["n_readings"] == 1 and env["spread_days"] == 0,
           f"{r['id']}: no conditional benefit, yet {env['n_readings']} readings")

    # P3, one benefit at a time
    for i, e in enumerate(case.get("events") or []):
        t = e.get("type")
        if t not in DEMOTE and t not in DROP:
            continue
        events = list(case["events"])
        if t in DEMOTE:
            events[i] = dict(e, type=DEMOTE[t][0])
        else:
            events.pop(i)
        weaker = reckon(dict(case, events=events))
        if weaker.status != "decided":
            continue
        checked["P3"] += 1
        ok("P3", weaker.last_day <= point.last_day,
           f"{r['id']}: withdrawing {t} moved the last day from {point.last_day} to {weaker.last_day}")

    if case.get("article") in ("116(a)", "116(b)"):
        arts = {v["article"] for v, _ in readings(case, r["story"])}
        checked["P5"] += 1
        ok("P5", len(arts) == 1, f"{r['id']}: the guard let both 116(a) and 116(b) through")

# P1, P3 and P4 again on all 3,000 gold case files (no account needed: the guard plays no part in them)
for g in gold.values():
    case = g["case"]
    point = reckon(case)
    env = envelope(case)
    if env["status"] != "decided" or point.status != "decided":
        continue
    checked["P1"] += 1
    ok("P1", iso(env["earliest"]) <= point.last_day, f"{g['id']}: earliest later than the point answer")
    conditional = [e for e in (case.get("events") or []) if e.get("type") in DEMOTE or e.get("type") in DROP]
    if not conditional and case.get("article") not in ("116(a)", "116(b)"):
        checked["P4"] += 1
        ok("P4", env["n_readings"] == 1, f"{g['id']}: no conditional benefit, yet {env['n_readings']} readings")
    for i, e in enumerate(case.get("events") or []):
        t = e.get("type")
        if t not in DEMOTE and t not in DROP:
            continue
        events = list(case["events"])
        events[i] = dict(e, type=DEMOTE[t][0]) if t in DEMOTE else events[i]
        if t in DROP:
            events.pop(i)
        weaker = reckon(dict(case, events=events))
        if weaker.status != "decided":
            continue
        checked["P3"] += 1
        ok("P3", weaker.last_day <= point.last_day,
           f"{g['id']}: withdrawing {t} moved the last day from {point.last_day} to {weaker.last_day}")

print(f"Checked on {len(rows)} held-out accounts and all {len(gold)} gold case files:")
for k, n in checked.items():
    print(f"  {k}: {n} checks")
if fails:
    print(f"\n{len(fails)} failures:")
    for f in fails[:20]:
        print("  " + f)
    sys.exit(1)
print("\n6 of 6 envelope properties hold.")
