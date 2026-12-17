"""The word lists of guard.py, as JSON for the browser port (web/guard.js), and the guard's own answers to compare.

python eval/guard_words.py            prints the word lists
python eval/guard_words.py --cases    also prints guard.py's verdict on every saved case file, one JSON per line,
                                      for eval/crosscheck_guard_js_py.js
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
import guard


def words():
    zeros = sorted({ord(k) for k in guard.DIGITS if guard.DIGITS[k] == ord("0")})
    return {"zeros": zeros, "months": {str(m): names for m, names in guard.MONTHS.items()}, "high": guard.HIGH_COURT}


def cases():
    from score import parse_json
    rows = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")}
    for r in rows.values():
        yield "gold " + r["id"], r["case"], r["story"]
    for c in json.load(open(ROOT / "data/real_cases_v1.json")):
        if c.get("account") and c.get("case"):
            yield "real " + c["id"], c["case"], c["account"]
    for a in map(json.loads, open(ROOT / "results/baseline_answers_299x18.jsonl")):
        if a["kind"] == "reader":
            o = parse_json(a["text"])
            if isinstance(o, dict):
                yield f"{a['model']} {a['case_id']}", o, rows[a["case_id"]]["story"]


if __name__ == "__main__":
    print(json.dumps(words(), ensure_ascii=False))
    if "--cases" in sys.argv:
        for name, case, story in cases():
            try:
                g = guard.check(case, story)
            except Exception as e:
                g = {"error": type(e).__name__}
            print(json.dumps({"name": name, "case": case, "story": story, "py": g}, ensure_ascii=False, default=str))
