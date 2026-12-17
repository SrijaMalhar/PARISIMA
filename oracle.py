"""PARISIMA Oracle: a second, independent count of the Limitation Act, 1963.

Why this file exists
--------------------
PARISIMA's headline numbers are measured against gold case files whose labels
come from `reckoner.py`. A reader that agrees with the Reckoner 99.7% of the
time is only as right as the Reckoner. Nothing in that number tests the count
itself: if the engine were wrong in a corner of the Act, the gold would be
wrong in the same corner and the score would not move.

So this is a deliberately different implementation of the same statute,
written to be compared against the Reckoner on every gold case file PARISIMA
ships (differential testing against an independent oracle). It shares no code
with `reckoner.py`. Where the Reckoner computes dates and patches them with
arithmetic, the Oracle **counts days**: it walks the calendar one day at a
time from the day after time started and stops on the day the prescribed
number of countable days has been spent, treating every excluded stretch
(s.12(2), s.14, the Supreme Court's COVID-19 order) as days that simply do
not count. A period is not "a date plus three years"; it is a run of
countable days, and an exclusion removes days from the run rather than moving
a date. The two routes have to arrive at the same last day, and where they do
not, one of them is wrong about the Act.

What it does and does not share
-------------------------------
It shares the Act's own text (the Schedule periods, re-entered from the Act,
not read off the Reckoner's table) and PARISIMA's six published assumptions
A1-A6, which are a lawyer's reading of ambiguous points and not
implementation detail. Sharing those is the point: if the Oracle took a
different view of, say, whether an exclusion counts its first day, every case
would differ and the comparison would say nothing. It shares no function, no
control flow and no date arithmetic.

    python oracle.py < case.json        # one case file, same JSON shape as the Reckoner
    python test_oracle.py               # the differential test over every gold case file

Legal note: the Oracle is a testing instrument, not a second opinion for a
client. Where the two disagree, `results/oracle_diff.md` records the
disagreement and the point of the Act it turns on.
"""
from __future__ import annotations

import calendar
import json
import sys
from datetime import date, timedelta

# --- The Schedule, re-entered from the Act -------------------------------
# article -> (the period in the Act's own words, days or years, proceeding)
SCHEDULE = {
    "14":     ("three years", ("years", 3), "suit"),
    "15":     ("three years", ("years", 3), "suit"),
    "18":     ("three years", ("years", 3), "suit"),
    "19":     ("three years", ("years", 3), "suit"),
    "21":     ("three years", ("years", 3), "suit"),
    "22":     ("three years", ("years", 3), "suit"),
    "52":     ("three years", ("years", 3), "suit"),
    "54":     ("three years", ("years", 3), "suit"),
    "55":     ("three years", ("years", 3), "suit"),
    "59":     ("three years", ("years", 3), "suit"),
    "65":     ("twelve years", ("years", 12), "suit"),
    "113":    ("three years", ("years", 3), "suit"),
    "116(a)": ("ninety days", ("days", 90), "appeal"),
    "116(b)": ("thirty days", ("days", 30), "appeal"),
    "123":    ("thirty days", ("days", 30), "application"),
    "137":    ("three years", ("years", 3), "application"),
}
STARTS = {
    "14": {"goods_delivered"}, "15": {"credit_period_expired"}, "18": {"work_done"},
    "19": {"loan_made"}, "21": {"loan_made"}, "22": {"demand_made"}, "52": {"rent_became_due"},
    "54": {"date_fixed_for_performance", "refusal_noticed"}, "55": {"contract_broken"},
    "59": {"facts_first_known"}, "65": {"possession_became_adverse"}, "113": {"right_to_sue_accrued"},
    "116(a)": {"decree_date"}, "116(b)": {"decree_date"},
    "123": {"decree_date", "knowledge_of_decree"}, "137": {"right_to_apply_accrued"},
}
MONEY_CLAIMS = {"14", "15", "18", "19", "21", "22", "52", "113"}   # "a debt or legacy", s.19
FRESH_START = {"acknowledgment_signed": "s.18", "part_payment_with_written_record": "s.19"}
NO_EFFECT = {"acknowledgment_unsigned_or_oral", "part_payment_without_written_record"}
STRETCHES = {"prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"}
KNOWN_EVENTS = set(FRESH_START) | NO_EFFECT | STRETCHES

# Suo Motu WP(C) 3/2020, order of 10.01.2022: these days do not count, and
# whatever is left runs from 01.03.2022 with a floor of 90 days.
PANDEMIC = (date(2020, 3, 15), date(2022, 2, 28))
PANDEMIC_FLOOR = date(2022, 5, 29)


def _day(s):
    return date.fromisoformat(s) if s else None


def _anniversary(d: date, years: int) -> date:
    """A1: a year period ends on the same calendar date; 29 Feb maps to 28 Feb."""
    y = d.year + years
    return date(y, d.month, min(d.day, calendar.monthrange(y, d.month)[1]))


def _blocked(d: date, stretches) -> bool:
    """Is this a day that does not count at all?"""
    if PANDEMIC[0] <= d <= PANDEMIC[1]:
        return True
    return any(a <= d <= b for a, b in stretches)


def _last_day(anchor: date, period, stretches) -> date:
    """Walk the calendar from the day after `anchor` and stop when the period is spent.

    `stretches` are inclusive date ranges whose days do not count (A3). The
    walk reaches the same place as "the date plus three years, then pushed on
    by the excluded days", but it reaches it by spending days, so an exclusion
    that the shift itself walks into is handled without a second pass.
    """
    # Days at the very front that do not count push the start of the run along:
    # the period only begins to run when a countable day arrives (the balance
    # "becomes available with effect from" the first day that counts).
    start = anchor
    while _blocked(start + timedelta(days=1), stretches):
        start += timedelta(days=1)
    kind, n = period
    owed = (_anniversary(start, n) - start).days if kind == "years" else n
    cur, spent = start, 0
    while spent < owed:
        cur += timedelta(days=1)
        if not _blocked(cur, stretches):
            spent += 1
    if start != anchor and cur < PANDEMIC_FLOOR and PANDEMIC[0] <= anchor <= PANDEMIC[1]:
        cur = PANDEMIC_FLOOR          # the order's own floor of 90 days from 01.03.2022
    elif anchor < PANDEMIC[0] <= cur and cur < PANDEMIC_FLOOR:
        cur = PANDEMIC_FLOOR
    return cur


def _filable(d: date, holidays) -> date:
    """s.4: a last day the court is closed is kept open until it reopens (A2)."""
    while d.weekday() == 6 or d in holidays:
        d += timedelta(days=1)
    return d


def count(case: dict, holidays=None) -> dict:
    """Return {status, last_day, verdict, margin_days} for a case file."""
    holidays = set(holidays or ())
    art = str(case.get("article", "")).strip()
    if art not in SCHEDULE:
        return {"status": "invalid", "last_day": None, "verdict": None, "margin_days": None,
                "why": f"Article {art!r} is not one of the sixteen"}
    words, period, proceeding = SCHEDULE[art]
    begin = case.get("start_event") or {}
    if begin.get("type") not in STARTS[art]:
        return {"status": "invalid", "last_day": None, "verdict": None, "margin_days": None,
                "why": f"{begin.get('type')!r} does not start time under Article {art}"}

    # `missing_facts` are questions for the lawyer, not facts the count needs:
    # they are carried alongside the answer and do not stop the count, which is
    # what the Reckoner does and what the gold labels record.
    asked, carried = [], list(case.get("missing_facts") or [])
    anchor = _day(begin.get("date"))
    if anchor is None:
        asked.append("start date")
    events = sorted(case.get("events") or [], key=lambda e: e.get("date") or "9999")
    for e in events:
        if e.get("type") not in KNOWN_EVENTS:
            return {"status": "invalid", "last_day": None, "verdict": None, "margin_days": None,
                    "why": f"unknown event {e.get('type')!r}"}
        if e.get("date") is None:
            asked.append(f"date of the {e['type']}")
        elif e["type"] in STRETCHES and e.get("end_date") is None:
            asked.append(f"end of the {e['type']}")
    if asked:
        return {"status": "ask", "last_day": None, "verdict": None, "margin_days": None,
                "why": asked + carried}

    # Walk the events in date order. A fresh start under s.18 or s.19 moves the
    # anchor and drops the exclusions already spent; later stretches are added
    # to the run from the new anchor.
    # A5 reads s.6 against "the time from which the prescribed period is to be
    # reckoned", and PARISIMA reads that as the original start even where s.18 or
    # s.19 later begins a fresh period. The Reckoner reads it the same way, so
    # the two implementations differ on counting and not on the assumption.
    origin = anchor
    stretches, disability_to = [], None
    for e in events:
        when, kind = _day(e["date"]), e["type"]
        if kind in NO_EFFECT:
            continue
        if kind in FRESH_START:
            if proceeding != "suit":
                continue
            if kind == "part_payment_with_written_record" and art not in MONEY_CLAIMS:
                continue
            if when <= _last_day(anchor, period, stretches):      # A4: before it ran out
                anchor, stretches, disability_to = when, [], None
            continue
        ends = _day(e["end_date"])
        if kind == "prior_proceeding_wrong_court":
            if proceeding == "appeal":
                continue                                  # s.14 is for suits and applications
            if when <= _last_day(anchor, period, stretches):
                stretches.append((when, ends))
        elif kind == "certified_copy_applied":
            if proceeding != "appeal":
                continue                                  # s.12(2) is for appeals
            if when <= _last_day(anchor, period, stretches):
                stretches.append((when, ends))
        elif kind == "legal_disability":
            if when <= origin:                            # A5: it must exist when time would start
                disability_to = ends

    end = _last_day(anchor, period, stretches)
    if disability_to is not None:
        kind, n = period
        capped = ("years", min(n, 3)) if kind == "years" else period   # s.8
        end = max(end, _last_day(disability_to, capped, stretches))
    end = _filable(end, holidays)

    filed, asof = _day(case.get("filing_date")), _day(case.get("as_of_date"))
    verdict = margin = None
    if filed:
        margin = (end - filed).days
        verdict = "in_time" if filed <= end else "late"
    elif asof:
        margin = (end - asof).days
        verdict = "open" if asof <= end else "expired"
    return {"status": "decided", "last_day": end.isoformat(), "verdict": verdict,
            "margin_days": margin, "why": f"Article {art}: {words}", "questions": carried}


if __name__ == "__main__":
    print(json.dumps(count(json.load(sys.stdin)), indent=2))
