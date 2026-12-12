"""The invented-row checker keeps every verified benchmark row and rejects corrupted labels."""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from verify_invented import verify  # noqa: E402

rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")]
assert all(not verify(r["story"], json.dumps(r["case"], ensure_ascii=False))[1] for r in rows), "a gold row was rejected"

random.seed(7)
caught = 0
for r in rows:
    c = json.loads(json.dumps(r["case"]))
    kind = random.choice(["trigger", "date", "article", "proceeding"])
    if kind == "trigger":
        c["start_event"]["type"] = "contract_broken" if c["article"] != "55" else "loan_made"
    elif kind == "date":
        c["as_of_date"] = "2031-01-01"
    elif kind == "article":
        c["article"] = "999"
    else:
        c["proceeding"] = "application" if c["proceeding"] != "application" else "suit"
    caught += bool(verify(r["story"], "```json\n" + json.dumps(c) + "\n```")[1])
assert caught == len(rows), f"only {caught} of {len(rows)} corrupted rows were caught"
print(f"ok  {len(rows)} gold rows kept, {caught} corrupted rows rejected")
