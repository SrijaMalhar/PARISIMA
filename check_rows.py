"""Grade invented PARISIMA rows before any of them is used for training.

Usage: python check_rows.py rows.(csv|jsonl) [--out graded.jsonl]

Every row gets a list of failed checks. A row is kept only if it fails none.
The Reckoner then labels each kept row with its last day and verdict.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import re
import sys
from datetime import date

from reckoner import ARTICLES, EVENT_TYPES, reckon

KEYS = {"proceeding", "article", "claim", "start_event", "events", "filing_date", "as_of_date", "missing_facts"}
FORBIDDEN = re.compile(r"time[- ]barred|within limitation|\barticle\b|\bsection\b|limitation act", re.I)
MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august", "september",
     "october", "november", "december"], 1)}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})
MONTHS["sept"] = 9
MON = r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?"
ORD = r"(\d{1,2})(?:st|nd|rd|th)?"
PATTERNS = [
    (re.compile(rf"\b{ORD}\s*(?:of\s+)?{MON},?\s+(\d{{4}})", re.I), "dmy"),
    (re.compile(rf"\b{MON}\s+{ORD},?\s+(\d{{4}})", re.I), "mdy"),
    (re.compile(r"\b(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})\b"), "num_dmy"),
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), "iso"),
    (re.compile(rf"\b(\d{{1,2}})-{MON}-(\d{{4}})", re.I), "dmy"),
]


def dates_in_text(text: str) -> set[date]:
    found = set()
    for rx, kind in PATTERNS:
        for m in rx.finditer(text):
            try:
                if kind == "dmy":
                    d, mo, y = int(m.group(1)), MONTHS[m.group(2).lower()[:3]], int(m.group(3))
                elif kind == "mdy":
                    mo, d, y = MONTHS[m.group(1).lower().rstrip(".")[:3]], int(m.group(2)), int(m.group(3))
                elif kind == "num_dmy":
                    d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
                else:
                    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
                found.add(date(y, mo, d))
            except (ValueError, KeyError):
                pass
    return found


def json_dates(case: dict) -> set[date]:
    out = set()
    def add(s):
        if s:
            try:
                out.add(date.fromisoformat(s))
            except ValueError:
                out.add(None)
    add((case.get("start_event") or {}).get("date"))
    for e in case.get("events") or []:
        add(e.get("date")); add(e.get("end_date"))
    add(case.get("filing_date")); add(case.get("as_of_date"))
    return out


def load(path: str) -> list[dict]:
    if path.endswith(".jsonl"):
        return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if path.endswith(".json"):
        data = json.load(open(path, encoding="utf-8"))
        return data if isinstance(data, list) else data.get("rows", [])
    return list(csv.DictReader(open(path, encoding="utf-8")))


def pick(row: dict, *names):
    for n in names:
        for k in row:
            if k.lower() == n:
                return row[k]
    return None


def normalise_article(case: dict, prompt: str) -> str:
    art = str(case.get("article", "")).strip()
    if art == "116":
        return "116(a)" if re.search(r"high court", prompt, re.I) else "116(b)"
    return art


def grade(row: dict) -> dict:
    prompt = pick(row, "prompt", "original_prompt", "instruction", "input") or ""
    comp = pick(row, "completion", "original_completion", "response", "output") or ""
    fails, case = [], None
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", comp.strip())
    try:
        case = json.loads(raw)
    except Exception:
        return {"prompt": prompt, "completion": comp, "fails": ["C1_json"], "case": None, "reckoner": None}
    if set(case) != KEYS:
        fails.append("C2_keys")
    art = normalise_article(case, prompt)
    case["article"] = art
    if art not in ARTICLES:
        fails.append("C3_article")
    else:
        se = case.get("start_event") or {}
        if se.get("type") not in ARTICLES[art][2]:
            fails.append("C4_trigger")
        if case.get("proceeding") != ARTICLES[art][3]:
            fails.append("C4b_proceeding")
    if any((e or {}).get("type") not in EVENT_TYPES for e in case.get("events") or []):
        fails.append("C5_event_type")
    jd = json_dates(case)
    if None in jd:
        fails.append("C6a_bad_date_format")
    pdates = dates_in_text(prompt)
    if not {d for d in jd if d} <= pdates:
        fails.append("C6_json_date_not_in_prompt")
    if not pdates <= {d for d in jd if d}:
        fails.append("C7_prompt_date_not_in_json")
    words = len(prompt.split())
    if not 110 <= words <= 280:
        fails.append("C8_length")
    if FORBIDDEN.search(prompt):
        fails.append("C9_gives_answer")
    nulls = (case.get("start_event") or {}).get("date") is None or case.get("as_of_date") is None or \
        any(e.get("date") is None for e in case.get("events") or [])
    if nulls != bool(case.get("missing_facts")):
        fails.append("C10_missing_facts")
    try:
        sd = date.fromisoformat((case.get("start_event") or {}).get("date") or "1900-01-01")
        fd = case.get("filing_date") and date.fromisoformat(case["filing_date"])
        if fd and fd < sd:
            fails.append("C11_chronology")
        for e in case.get("events") or []:
            if e.get("date") and e.get("end_date") and e["end_date"] < e["date"]:
                fails.append("C11_chronology")
    except ValueError:
        pass
    if art == "19" and re.search(r"(repay|return|pay (it )?back)[^.]{0,60}\b(by|on|before)\b", prompt, re.I):
        fails.append("C12_art19_fixed_date")   # fixed repayment date -> Art 113 from the due date
    rk = None
    if not {"C1_json", "C3_article", "C4_trigger", "C5_event_type", "C6a_bad_date_format"} & set(fails):
        try:
            rk = reckon(case).to_dict()
            if rk["status"] == "invalid":
                fails.append("C13_reckoner_invalid")
        except Exception as ex:  # noqa: BLE001
            fails.append(f"C13_reckoner_error:{type(ex).__name__}")
    return {"prompt": prompt, "completion": comp, "case": case, "fails": sorted(set(fails)), "reckoner": rk,
            "words": words}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = load(a.path)
    graded = [grade(r) for r in rows]
    n = len(graded)
    ok = [g for g in graded if not g["fails"]]
    print(f"rows {n} | clean {len(ok)} ({100 * len(ok) / max(n, 1):.1f}%)")
    fc = collections.Counter(f for g in graded for f in g["fails"])
    for f, c in fc.most_common():
        print(f"  {f:34s} {c:5d}  {100 * c / n:5.1f}%")
    cases = [g["case"] for g in graded if g["case"]]
    print("articles:", dict(collections.Counter(c.get("article") for c in cases).most_common()))
    print("events:", dict(collections.Counter(e.get("type") for c in cases for e in c.get("events") or []).most_common()))
    print("no-event rows:", sum(1 for c in cases if not c.get("events")))
    rks = [g["reckoner"] for g in graded if g["reckoner"]]
    print("status:", dict(collections.Counter(r["status"] for r in rks)))
    print("verdicts:", dict(collections.Counter(r["verdict"] for r in rks)))
    print("flags:", dict(collections.Counter(f for r in rks for f in r["flags"])))
    print("words min/median/max:", min(g["words"] for g in graded if "words" in g) if graded else None,
          sorted(g.get("words", 0) for g in graded)[n // 2] if n else None,
          max(g.get("words", 0) for g in graded) if graded else None)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for g in graded:
                f.write(json.dumps(g, default=str, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
