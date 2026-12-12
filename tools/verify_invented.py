"""Check every invented row before it is trusted.

Adaption Invent writes both the account and its case file, so a label can be wrong (Visualize found trigger
events that do not fit Article 55 in about 64% of those rows in one invented set). This keeps a row only if:

  V1  the completion is one JSON object with exactly the reader's keys
  V2  the article is in the Schedule list and its proceeding type matches (suit / appeal / application)
  V3  the start event is a trigger that article allows, and every event type is a known one
  V4  certified-copy time appears only in appeals; restart events only where s.18 / s.19 can apply
  V5  the grounding guard passes: every date is written in the account, dates are in a possible order,
      the Reckoner accepts the file, and 116(a) / 116(b) match whether the High Court is named
  V6  the account does not give the answer away ("time-barred", "Article", "Limitation Act", ...)

Usage:
  python tools/verify_invented.py export.csv  [--prompt-col prompt] [--completion-col completion] [--out kept.jsonl]
Accepts CSV, JSON or JSONL exports. Prints a per-reason and per-script report and writes a JSON summary.
"""
import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from guard import check                                         # noqa: E402
from reckoner import ARTICLES, EVENT_TYPES, DEBT_ARTICLES       # noqa: E402

KEYS = {"proceeding", "article", "claim", "start_event", "events", "filing_date", "as_of_date", "missing_facts"}
GIVEAWAY = re.compile(r"time[- ]?barred|within limitation|limitation act|\barticle\s*\d|\bsection\s*\d", re.I)
SCRIPTS = [("devanagari", 0x0900, 0x097F), ("bengali", 0x0980, 0x09FF), ("gurmukhi", 0x0A00, 0x0A7F),
           ("gujarati", 0x0A80, 0x0AFF), ("tamil", 0x0B80, 0x0BFF), ("telugu", 0x0C00, 0x0C7F),
           ("kannada", 0x0C80, 0x0CFF), ("malayalam", 0x0D00, 0x0D7F),
           ("odia", 0x0B00, 0x0B7F), ("urdu", 0x0600, 0x06FF)]


def script_of(text):
    counts = Counter()
    for ch in text or "":
        o = ord(ch)
        for name, lo, hi in SCRIPTS:
            if lo <= o <= hi:
                counts[name] += 1
                break
    return counts.most_common(1)[0][0] if counts and counts.most_common(1)[0][1] >= 20 else "roman"


def parse_json(s):
    s = (s or "").strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
    try:
        v = json.loads(s)
    except (json.JSONDecodeError, TypeError):
        return None
    return v if isinstance(v, dict) else None


def account_of(prompt):
    """Invented prompts are bare accounts; translated reader prompts carry the instructions first."""
    p = prompt or ""
    for marker in ("Client's account:", "Client’s account:"):
        if marker in p:
            return p.split(marker, 1)[1].strip()
    return p.strip()


def verify(prompt, completion):
    account = account_of(prompt)
    case = parse_json(completion)
    if case is None:
        return None, ["V1 completion is not one JSON object"]
    reasons = []
    if set(case) != KEYS:
        reasons.append("V1 keys differ from the reader's case file")
    art = str(case.get("article", "")).replace(" ", "")
    case["article"] = art
    spec = ARTICLES.get(art)
    if spec is None:
        reasons.append(f"V2 article '{art}' is not in the Schedule list")
    elif case.get("proceeding") != spec[3]:
        reasons.append(f"V2 article {art} is for {"an" if spec[3][0] in "aeiou" else "a"} {spec[3]}, but the file says '{case.get('proceeding')}'")
    se = case.get("start_event") or {}
    if spec and se.get("type") not in spec[2]:
        reasons.append(f"V3 trigger '{se.get('type')}' does not fit article {art}")
    events = case.get("events") or []
    if not isinstance(events, list):
        reasons.append("V3 events is not a list")
        events = []
    for e in events:
        t = (e or {}).get("type")
        if t not in EVENT_TYPES:
            reasons.append(f"V3 unknown event type '{t}'")
        elif t == "certified_copy_applied" and case.get("proceeding") != "appeal":
            reasons.append("V4 certified-copy time outside an appeal")
        elif t == "part_payment_with_written_record" and art not in DEBT_ARTICLES:
            reasons.append(f"V4 part payment (s.19) in article {art}, which is not a debt")
    if not reasons:
        g = check(case, account)
        reasons += ["V5 " + p for p in g["problems"]]
    if GIVEAWAY.search(account):
        reasons.append("V6 the account states the legal answer")
    return case, reasons


def load(path):
    p = Path(path)
    text = p.read_text(encoding="utf-8")
    if p.suffix == ".csv":
        return list(csv.DictReader(text.splitlines()))
    if p.suffix == ".jsonl":
        return [json.loads(l) for l in text.splitlines() if l.strip()]
    data = json.loads(text)
    return data if isinstance(data, list) else data.get("rows", [])


def pick(row, wanted, *fallbacks):
    for k in [wanted, *fallbacks]:
        if k and k in row and row[k]:
            return row[k]
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--prompt-col", default=None)
    ap.add_argument("--completion-col", default=None)
    ap.add_argument("--out", default="kept.jsonl")
    ap.add_argument("--report", default="verify_report.json")
    a = ap.parse_args()

    kept, why, by_script, kept_script, n = [], Counter(), Counter(), Counter(), 0
    for f in a.files:
        for row in load(f):
            prompt = pick(row, a.prompt_col, "prompt", "original_prompt", "enhanced_prompt")
            completion = pick(row, a.completion_col, "completion", "original_completion", "enhanced_completion")
            n += 1
            sc = script_of(account_of(prompt))
            by_script[sc] += 1
            case, reasons = verify(prompt, completion)
            if reasons:
                why[reasons[0].split(" ", 1)[0] + " " + re.sub(r"'[^'\s]*'|\d{4}-\d\d-\d\d|\b\d+(\([ab]\))?", "…", reasons[0].split(" ", 1)[1])] += 1
                continue
            kept.append({"story": account_of(prompt), "case": case, "script": sc, "source": Path(f).name})
            kept_script[sc] += 1

    Path(a.out).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept), encoding="utf-8")
    report = {"rows": n, "kept": len(kept), "kept_pct": round(100 * len(kept) / max(n, 1), 1),
              "first_reason_rejected": dict(why.most_common()),
              "by_script": {s: {"rows": by_script[s], "kept": kept_script[s]} for s in sorted(by_script)}}
    Path(a.report).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(kept)} of {n} rows kept ({report['kept_pct']}%)")
    for r, c in why.most_common(12):
        print(f"  {c:6d}  {r}")
    for s, v in report["by_script"].items():
        print(f"  {s:11s} {v['kept']:6d} / {v['rows']}")


if __name__ == "__main__":
    main()
