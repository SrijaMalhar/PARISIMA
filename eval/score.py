"""PARISIMA scoring: the same rules used for the 9-model baseline (results/baseline_bench299.json).

A reader output is a case-file JSON. We parse it, run the Reckoner on it, and compare with the gold label.
Metrics (over ALL cases; a missing or unparseable answer counts as wrong):
  json      - output parses as a JSON object
  article   - article string matches gold (spaces removed, case-insensitive)
  verdict   - gold "ask" cases: Reckoner also says ask; otherwise Reckoner decides and the verdict matches
  last_day  - gold "ask" cases: Reckoner also says ask; otherwise Reckoner's last day equals gold (headline metric)
"""
import json, re
from reckoner import reckon


def parse_json(text):
    if not text:
        return None
    t = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t.strip())
    try:
        o = json.loads(t)
        return o if isinstance(o, dict) else None
    except Exception:
        pass
    m = re.search(r"\{.*\}", t, flags=re.S)
    if m:
        try:
            o = json.loads(m.group(0))
            return o if isinstance(o, dict) else None
        except Exception:
            return None
    return None


def score_reader(text, gold_case, gold_label):
    s = {"json": False, "article": False, "verdict": False, "last_day": False}
    o = parse_json(text)
    if o is None:
        return s
    s["json"] = True
    s["article"] = re.sub(r"\s", "", str(o.get("article") or "")).lower() == gold_case["article"].lower()
    try:
        rk = reckon(o).to_dict()
    except Exception:
        rk = {"status": "invalid", "last_day": None, "verdict": None}
    if gold_label["status"] == "ask":
        s["verdict"] = s["last_day"] = rk["status"] == "ask"
    else:
        s["verdict"] = rk["status"] == "decided" and rk["verdict"] == gold_label["verdict"]
        s["last_day"] = rk["status"] == "decided" and rk["last_day"] == gold_label["last_day"]
    return s


def summarise(results):
    n = len(results)
    out = {k: round(100 * sum(r[k] for r in results) / n, 1) for k in ("json", "article", "verdict", "last_day")}
    out["n"] = n
    return out
