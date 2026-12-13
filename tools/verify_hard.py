"""Accept or reject a written HARD account (gen_hard.py) before it can become a training row.

A row is accepted only if:
  1. every date string the writer was given (case dates and distractor dates) appears in the account verbatim;
  2. the account contains no other full date (guard.account_dates finds only the planned dates);
  3. the gold case file passes the grounding guard on this account (so a perfect reader would not be blocked);
  4. the account names the High Court for Article 116(a) and does not for 116(b);
  5. the account avoids the banned words (time-barred, limitation, Article, Section).

Usage: python tools/verify_hard.py data/gold_hard.jsonl stories.jsonl --out data/hard_verified.jsonl
stories.jsonl lines: {"id": ..., "story": ...}
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from guard import account_dates, check, names_high_court  # noqa: E402

BANNED = re.compile(r"time[- ]?barred|limitation|\barticle\b|\bsection\b|परिसीमा|मियाद|কালসীমা|காலவரம்பு|పరిమితి|ಮಿತಿ", re.I)


def verify(row: dict, story: str) -> list[str]:
    problems = []
    planned = set()
    strings = dict(row["date_strings"])
    for d in row["distractors"]:
        strings["distractor_" + d["key"]] = d["string"]
    for key, s in strings.items():
        if s not in story:
            problems.append(f"missing date {key}: {s!r}")
    for k, v in [("start", row["case"]["start_event"]["date"]), ("filing", row["case"]["filing_date"]),
                 ("as_of", row["case"]["as_of_date"])]:
        if v:
            planned.add(v)
    for e in row["case"]["events"]:
        planned |= {e["date"], e.get("end_date")}
    planned |= {d["date"] for d in row["distractors"]}
    planned.discard(None)
    extra = account_dates(story) - planned
    if extra:
        problems.append(f"unplanned dates: {sorted(extra)}")
    g = check(row["case"], story)
    if not g["ok"]:
        problems.append("gold case file fails the guard: " + "; ".join(g["problems"]))
    art = row["case"]["article"]
    if art == "116(a)" and not names_high_court(story):
        problems.append("116(a) account does not name the High Court")
    if art == "116(b)" and names_high_court(story):
        problems.append("116(b) account names the High Court")
    if BANNED.search(story):
        problems.append("uses a banned legal word")
    n = len(story.split())
    if n < 80:
        problems.append(f"too short ({n} words)")
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gold")
    ap.add_argument("stories")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    gold = {json.loads(l)["id"]: json.loads(l) for l in open(a.gold, encoding="utf-8")}
    ok, bad, reasons = [], 0, {}
    for l in open(a.stories, encoding="utf-8"):
        s = json.loads(l)
        r = gold.get(s["id"])
        if r is None or not s.get("story"):
            bad += 1
            continue
        p = verify(r, s["story"])
        if p:
            bad += 1
            k = p[0].split(":")[0]
            reasons[k] = reasons.get(k, 0) + 1
        else:
            ok.append({**r, "story": s["story"]})
    with open(a.out, "w", encoding="utf-8") as f:
        for r in ok:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"accepted {len(ok)}, rejected {bad}", json.dumps(reasons, ensure_ascii=False))


if __name__ == "__main__":
    main()
