"""Build VERIFIED preference pairs for the PARISIMA reader.

Adaption's Invent preference sets were audited and not used: their "chosen" answers were often not valid case files
(invented trigger types, both answers nested inside "chosen"). These pairs are built the other way round, like the
rest of PARISIMA: the chosen answer is the Reckoner-verified gold case file, and the rejected answer is the same
case file with ONE realistic mistake. A pair is kept only if the mistake changes what the lawyer would be told
(the verdict, the last day, or ask-versus-decide), so every pair teaches something that matters.

Mistakes (each one seen in hosted-model or reader errors):
  distractor_start   a legally irrelevant date from the account (legal notice, invoice, reminder...) used as the start
  appeal_court       116(a) and 116(b) swapped (High Court appeal 90 days vs lower court 30 days)
  oral_ack           an oral or unsigned promise recorded as a signed acknowledgment (s.18)
  cash_payment       a cash part payment with nothing in writing recorded as one with a written record (s.19)
  invented_date      a date the client never gave (start date filled in when the right answer is to ask)
  confusable_article a neighbouring article (19 vs 113, 14 vs 15, 21 vs 19, 54 vs 113)

Usage: python tools/make_pref_pairs.py data/hard_verified.jsonl --out data/pref_pairs.jsonl
"""
import argparse
import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prompts import READER_INSTRUCTIONS  # noqa: E402
from reckoner import reckon  # noqa: E402

CONFUSABLE = {"19": "113", "113": "19", "14": "15", "15": "14", "21": "19", "54": "113", "18": "113", "22": "19"}
TRIGGER_FOR = {"113": "right_to_sue_accrued", "19": "loan_made", "15": "credit_period_expired", "14": "goods_delivered"}


def compact(case):
    return json.dumps(case, ensure_ascii=False, separators=(",", ":"))


def outcome(case):
    try:
        r = reckon(case).to_dict()
    except Exception:
        return ("invalid",)
    return (r["status"], r.get("verdict"), r.get("last_day"))


def mistakes(row, rng):
    c = row["case"]
    out = []
    if c["start_event"]["date"] and row.get("distractors"):
        d = rng.choice(row["distractors"])
        m = copy.deepcopy(c)
        m["start_event"]["date"] = d["date"]
        out.append(("distractor_start", m))
    if c["article"] in ("116(a)", "116(b)"):
        m = copy.deepcopy(c)
        m["article"] = "116(b)" if c["article"] == "116(a)" else "116(a)"
        m["claim"] = "first appeal to district court" if m["article"] == "116(b)" else "first appeal to High Court"
        out.append(("appeal_court", m))
    for e_from, e_to, name in (("acknowledgment_unsigned_or_oral", "acknowledgment_signed", "oral_ack"),
                               ("part_payment_without_written_record", "part_payment_with_written_record", "cash_payment")):
        if any(e["type"] == e_from for e in c["events"]):
            m = copy.deepcopy(c)
            for e in m["events"]:
                if e["type"] == e_from:
                    e["type"] = e_to
            out.append((name, m))
    if not c["start_event"]["date"] and row.get("distractors"):
        m = copy.deepcopy(c)
        m["start_event"]["date"] = rng.choice(row["distractors"])["date"]
        m["missing_facts"] = []
        out.append(("invented_date", m))
    if c["article"] in CONFUSABLE:
        m = copy.deepcopy(c)
        m["article"] = CONFUSABLE[c["article"]]
        if m["article"] in TRIGGER_FOR:
            m["start_event"]["type"] = TRIGGER_FOR[m["article"]]
        out.append(("confusable_article", m))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    rows = [json.loads(l) for l in open(a.src, encoding="utf-8")]
    pairs, kinds = [], {}
    for r in rows:
        gold = outcome(r["case"])
        cands = [(k, m) for k, m in mistakes(r, rng) if outcome(m) != gold and outcome(m)[0] != "invalid"]
        if not cands:
            continue
        k, m = rng.choice(cands)
        kinds[k] = kinds.get(k, 0) + 1
        pairs.append({"id": r["id"], "prompt": READER_INSTRUCTIONS + "\n\nClient's account:\n" + r["story"],
                      "chosen": compact(r["case"]), "rejected": compact(m), "mistake": k,
                      "gold_outcome": list(gold), "rejected_outcome": list(outcome(m))})
    with open(a.out, "w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"pairs {len(pairs)} of {len(rows)} rows", kinds)


if __name__ == "__main__":
    main()
