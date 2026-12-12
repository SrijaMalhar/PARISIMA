"""Court-scale throughput: how fast the deterministic half of PARISIMA runs on one ordinary CPU core.

Times the Reckoner on 120,000 case files (the 3,000 gold cases, 40 times), the grounding guard on 29,900
account/case pairs (the 299 test cases, 100 times) and the limitation note on 29,900 case files.
Writes results/scale_bench.json.
"""
import json, platform, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from guard import check
from note import limitation_note
from reckoner import reckon

gold = [json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8")]
tests = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")]

def timed(fn, items):
    t = time.perf_counter()
    for x in items:
        fn(x)
    return time.perf_counter() - t

cases = [g["case"] for g in gold] * 40
t_r = timed(reckon, cases)
pairs = tests * 100
t_g = timed(lambda r: check(r["case"], r["story"]), pairs)
t_n = timed(lambda r: limitation_note(r["case"]), pairs)
PENDING = 50_300_000   # about 5.03 crore cases pending in Indian courts (NJDG, Aug 2026)
res = {"cpu": platform.processor() or platform.machine(), "python": platform.python_version(), "single_core": True,
       "reckoner": {"n": len(cases), "seconds": round(t_r, 2), "per_second": round(len(cases) / t_r)},
       "guard": {"n": len(pairs), "seconds": round(t_g, 2), "per_second": round(len(pairs) / t_g)},
       "note": {"n": len(pairs), "seconds": round(t_n, 2), "per_second": round(len(pairs) / t_n)}}
per_case = t_r / len(cases) + t_g / len(pairs) + t_n / len(pairs)
res["all_three_per_case_ms"] = round(1000 * per_case, 3)
res["hours_for_all_pending_cases_one_core"] = round(PENDING * per_case / 3600, 1)
json.dump(res, open(ROOT / "results/scale_bench.json", "w"), indent=1)
print(json.dumps(res, indent=1))
