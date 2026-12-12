"""Measures the grounding guard on every hosted-model reader answer (results/baseline_answers_299x18.jsonl).

The question that matters is not how many wrong answers the guard rejects in total: an answer the Reckoner already
rejects as invalid never reaches a client. It is how many SILENT errors (the Reckoner would have produced a deadline,
and it is wrong) the guard stops, and how many correct deadlines it blocks by mistake.
Writes results/guard_eval.json.
"""
import json, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from guard import check
from score import parse_json
from reckoner import reckon

rows = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")}
gold_flags = sum(not check(r["case"], r["story"])["ok"] for r in rows.values())
answers = [json.loads(l) for l in open(ROOT / "results/baseline_answers_299x18.jsonl")]


def outcome(case, story, label):
    try:
        rk = reckon(case).to_dict()
    except Exception:
        rk = {"status": "invalid"}
    g = check(case, story)
    decided = rk["status"] == "decided"
    right = (label["status"] == "ask" and rk["status"] == "ask") or (label["status"] != "ask" and decided and rk["last_day"] == label["last_day"])
    dangerous = label["status"] != "ask" and decided and (rk["last_day"] > label["last_day"] or (label["verdict"] in ("late", "expired") and rk["verdict"] in ("in_time", "open")))
    rule = None
    if not g["ok"]:
        p = g["problems"][0]
        rule = "G4 court" if "116(" in p else "G1 date" if "does not appear" in p or "not a valid date" in p else "G2 order" if (" after " in p or " before " in p) else "G3 Reckoner"
    return decided, right, dangerous, g["ok"], rule


per = collections.defaultdict(collections.Counter)
for a in answers:
    if a["kind"] != "reader":
        continue
    r = rows[a["case_id"]]
    o = parse_json(a["text"])
    c = per[a["model"]]
    c["answers"] += 1
    if o is None:
        c["unreadable"] += 1
        continue
    decided, right, dangerous, ok, rule = outcome(o, r["story"], r["label"])
    if decided:
        c["silent_right" if right else "silent_wrong"] += 1
        if right and not ok:
            c["right_blocked"] += 1
        if not right and not ok:
            c["silent_wrong_stopped"] += 1; c["stopped_by_" + rule] += 1
        if dangerous:
            c["dangerous"] += 1
            if not ok:
                c["dangerous_stopped"] += 1
tot = sum(per.values(), collections.Counter())
res = {"gold_case_files_flagged": gold_flags, "total": dict(tot), "per_model": {m: dict(c) for m, c in sorted(per.items())}}
json.dump(res, open(ROOT / "results/guard_eval.json", "w"), indent=1)
print(f"gold case files wrongly flagged: {gold_flags} of {len(rows)}")
print(f"deadlines the hosted readers would have produced: {tot['silent_right'] + tot['silent_wrong']}, of which wrong: {tot['silent_wrong']}")
print(f"silent wrong deadlines stopped: {tot['silent_wrong_stopped']} of {tot['silent_wrong']}  ({ {k[11:]: v for k, v in tot.items() if k.startswith('stopped_by_')} })")
print(f"dangerous deadlines (more time than the law gives) stopped: {tot['dangerous_stopped']} of {tot['dangerous']}")
print(f"correct deadlines blocked by mistake: {tot['right_blocked']} of {tot['silent_right']}")
for m, c in sorted(per.items()):
    n = c["silent_right"] + c["silent_wrong"]
    if n:
        print(f"  {m:34s} deadlines {n:3d} | wrong {c['silent_wrong']:2d} -> {c['silent_wrong'] - c['silent_wrong_stopped']:2d} after guard | dangerous {c['dangerous']:2d} -> {c['dangerous'] - c['dangerous_stopped']:2d} | correct blocked {c['right_blocked']}")
