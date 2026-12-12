"""Metamorphic test set: the same 299 accounts with every date moved by the same number of days.

A reader that truly reads must copy the new dates; one that leans on patterns from training will drift. Because the
Reckoner computes the label, the new gold last day and verdict are exact, not guessed: the case file is shifted, the
Reckoner is run again (Sundays, COVID window and all), and the account is rewritten with the shifted dates in the
same format and the same digits it used (ASCII, Devanagari, Bengali, Tamil, Telugu or Kannada).

An account is kept only if the rewrite is clean: every date it mentions is rewritten, the guard finds every shifted
date of the case file in the new text, and no bare year from the old dates is left behind.
Writes data/test_shifted.jsonl.
"""
import json, random, re, sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from guard import DIGITS, MONTHS, account_dates, check
from reckoner import reckon

EN_FULL = {m: n[0].capitalize() for m, n in MONTHS.items()}
EN_ABBR = {m: n[1].capitalize() for m, n in MONTHS.items() if len(n) > 1 and n[1].isascii() and len(n[1]) <= 4}
EN_OF = {n: m for m, names in MONTHS.items() for n in names if n.isascii()}
SCRIPTS = ["0123456789", "०१२३४५६७८९", "০১২৩৪৫৬৭৮৯", "௦௧௨௩௪௫௬௭௮௯", "౦౧౨౩౪౫౬౭౮౯", "೦೧೨೩೪೫೬೭೮೯"]
DMY = re.compile(r"(?<!\d)(\d{1,2})(\s*[./-]\s*)(\d{1,2})(\s*[./-]\s*)(\d{4})(?!\d)")
YMD = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
EN_NAMES = "|".join(sorted(EN_OF, key=len, reverse=True))
DMONY = re.compile(r"(?<!\d)(\d{1,2})(st|nd|rd|th)?((?:\s+of)?[\s,]*)(" + EN_NAMES + r")(\.?[\s,]*)(\d{4})(?!\d)", re.I)
MONDY = re.compile(r"(" + EN_NAMES + r")(\.?\s+)(\d{1,2})(st|nd|rd|th)?(,?\s*)(\d{4})(?!\d)", re.I)


def ordinal(d):
    return "th" if 11 <= d % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d % 10, "th")


def month_word(old, m):
    full = old.lower() == EN_FULL[EN_OF[old.lower()]].lower()
    w = EN_FULL[m] if full or m not in EN_ABBR else EN_ABBR[m]
    return w.upper() if old.isupper() else w if old[0].isupper() else w.lower()


def shift_story(story, off):
    """Rewrite every date in the story, moved by `off` days, keeping format and digits. None if not clean."""
    script = next((s for s in SCRIPTS[1:] if any(c in story for c in s)), SCRIPTS[0])
    ascii_text = story.translate(DIGITS)           # same length, so spans line up with the original
    back = str.maketrans("0123456789", script)
    spans = []

    def add(m, new):
        spans.append((m.start(), m.end(), new))

    for m in DMY.finditer(ascii_text):
        d0 = date(int(m.group(5)), int(m.group(3)), int(m.group(1))) + timedelta(days=off)
        dd = f"{d0.day:02d}" if len(m.group(1)) == 2 else str(d0.day)
        mm = f"{d0.month:02d}" if len(m.group(3)) == 2 else str(d0.month)
        add(m, f"{dd}{m.group(2)}{mm}{m.group(4)}{d0.year}")
    for m in YMD.finditer(ascii_text):
        d0 = date(int(m.group(1)), int(m.group(2)), int(m.group(3))) + timedelta(days=off)
        add(m, d0.isoformat())
    for m in DMONY.finditer(ascii_text):
        d0 = date(int(m.group(6)), EN_OF[m.group(4).lower()], int(m.group(1))) + timedelta(days=off)
        add(m, f"{d0.day}{ordinal(d0.day) if m.group(2) else ''}{m.group(3)}{month_word(m.group(4), d0.month)}{m.group(5)}{d0.year}")
    for m in MONDY.finditer(ascii_text):
        d0 = date(int(m.group(6)), EN_OF[m.group(1).lower()], int(m.group(3))) + timedelta(days=off)
        add(m, f"{month_word(m.group(1), d0.month)}{m.group(2)}{d0.day}{ordinal(d0.day) if m.group(4) else ''}{m.group(5)}{d0.year}")
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        return None
    out, last = [], 0
    for a, b, new in spans:
        out.append(story[last:a])
        out.append(new.translate(back) if script != SCRIPTS[0] else new)
        last = b
    out.append(story[last:])
    return "".join(out), len(spans)


def shift_case(case, off):
    c = json.loads(json.dumps(case))
    mv = lambda s: (date.fromisoformat(s) + timedelta(days=off)).isoformat() if s else s
    if c.get("start_event"):
        c["start_event"]["date"] = mv(c["start_event"].get("date"))
    for e in c.get("events") or []:
        e["date"] = mv(e.get("date"))
        e["end_date"] = mv(e.get("end_date"))
    c["filing_date"] = mv(c.get("filing_date"))
    c["as_of_date"] = mv(c.get("as_of_date"))
    return c


def main():
    rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")]
    kept, why = [], {}
    for r in rows:
        off = random.Random(r["id"]).randint(400, 2400)
        res = shift_story(r["story"], off)
        if res is None:
            why["overlap"] = why.get("overlap", 0) + 1; continue
        story, n_dates = res
        case = shift_case(r["case"], off)
        old_dates, new_dates = account_dates(r["story"]), account_dates(story)
        if len(old_dates) != len(new_dates) or old_dates & new_dates:
            why["dates not all rewritten"] = why.get("dates not all rewritten", 0) + 1; continue
        old_years = {d[:4] for d in old_dates} - {d[:4] for d in new_dates}
        if any(re.search(r"(?<!\d)" + y + r"(?!\d)", story.translate(DIGITS)) for y in old_years):
            why["old year left in text"] = why.get("old year left in text", 0) + 1; continue
        if not check(case, story)["ok"]:
            why["guard"] = why.get("guard", 0) + 1; continue
        rk = reckon(case).to_dict()
        label = {"status": rk["status"], "last_day": rk["last_day"], "verdict": rk["verdict"]} if rk["status"] == "decided" else {"status": "ask"}
        if (label["status"] == "ask") != (r["label"]["status"] == "ask"):
            why["status changed"] = why.get("status changed", 0) + 1; continue
        kept.append({"id": r["id"] + "s", "lang": r["lang"], "offset_days": off, "story": story, "case": case, "label": label,
                     "orig_last_day": r["label"].get("last_day")})
    with open(ROOT / "data/test_shifted.jsonl", "w", encoding="utf-8") as f:
        for k in kept:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    from collections import Counter
    print(f"kept {len(kept)} of {len(rows)} accounts | dropped: {why} | by language: {dict(Counter(k['lang'] for k in kept))}")
    print("labels:", dict(Counter(k['label']['status'] if k['label']['status'] == 'ask' else k['label']['verdict'] for k in kept)))
    moved = sum(1 for k in kept if k["label"].get("last_day") and k["label"]["last_day"] != k["orig_last_day"])
    print(f"gold last day changed in {moved} of {sum(1 for k in kept if k['label'].get('last_day'))} decided cases")


if __name__ == "__main__":
    main()
