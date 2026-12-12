"""PARISIMA Reckoner: deterministic limitation engine for Indian civil cases.

The reader model turns a narrative into a case file. This engine turns the
case file into a last day and a verdict. It never guesses a fact: if a date
the count needs is missing, it returns status "ask" with the questions.

Rules implemented (Limitation Act, 1963 unless noted):
  s.3    late suit, appeal or application is dismissed
  s.4    last day on a court holiday moves to the next working day
  s.5    condonation of delay: appeals and applications only, never suits
  s.6/8  legal disability: same period after it ends, capped at 3 years
  s.12(1) the day from which the period runs is excluded
  s.12(2) appeals: time requisite for a certified copy is excluded
  s.14   time spent in good faith in a court without jurisdiction is excluded
  s.18   signed written acknowledgment before expiry starts a fresh period
  s.19   part payment before expiry, recorded in the payer's writing,
         starts a fresh period
  SC order of 10.01.2022 (Suo Motu WP(C) 3/2020): 15.03.2020 to 28.02.2022
         excluded; at least 90 days from 01.03.2022 (to 29.05.2022)

Assumptions a lawyer should check are listed in ASSUMPTIONS and every result
carries the ones it relied on.
"""
from __future__ import annotations

import calendar
import json
import sys
from dataclasses import dataclass, field
from datetime import date, timedelta

# article -> (unit, amount, allowed triggers, proceeding)
ARTICLES = {
    "14":     ("y", 3,  {"goods_delivered"}, "suit"),
    "15":     ("y", 3,  {"credit_period_expired"}, "suit"),
    "18":     ("y", 3,  {"work_done"}, "suit"),
    "19":     ("y", 3,  {"loan_made"}, "suit"),
    "21":     ("y", 3,  {"loan_made"}, "suit"),
    "22":     ("y", 3,  {"demand_made"}, "suit"),
    "52":     ("y", 3,  {"rent_became_due"}, "suit"),
    "54":     ("y", 3,  {"date_fixed_for_performance", "refusal_noticed"}, "suit"),
    "55":     ("y", 3,  {"contract_broken"}, "suit"),
    "59":     ("y", 3,  {"facts_first_known"}, "suit"),
    "65":     ("y", 12, {"possession_became_adverse"}, "suit"),
    "113":    ("y", 3,  {"right_to_sue_accrued"}, "suit"),
    "116(a)": ("d", 90, {"decree_date"}, "appeal"),   # appeal to a High Court
    "116(b)": ("d", 30, {"decree_date"}, "appeal"),   # appeal to any other court
    "123":    ("d", 30, {"decree_date", "knowledge_of_decree"}, "application"),
    "137":    ("y", 3,  {"right_to_apply_accrued"}, "application"),
}

RESTARTS = {"acknowledgment_signed": "s.18", "part_payment_with_written_record": "s.19"}
# s.19 covers suits "in respect of a debt or legacy": money claims only
DEBT_ARTICLES = {"14", "15", "18", "19", "21", "22", "52", "113"}
IGNORED = {
    "acknowledgment_unsigned_or_oral": "s.18 needs a written, signed acknowledgment",
    "part_payment_without_written_record": "s.19 needs the payment recorded in the payer's writing",
}
EVENT_TYPES = set(RESTARTS) | set(IGNORED) | {
    "prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"}

COVID_FROM, COVID_TO = date(2020, 3, 15), date(2022, 2, 28)
COVID_RESUME = date(2022, 3, 1)
COVID_FLOOR = COVID_RESUME + timedelta(days=89)          # 29.05.2022

ASSUMPTIONS = {
    "A1": "Year periods end on the same calendar date (s.12(1) excludes the first day); 29 Feb maps to 28 Feb.",
    "A2": "Court holidays modelled as Sundays plus any dates passed in `holidays`; check the court's own calendar.",
    "A3": "s.12(2) and s.14 exclusions count both the first and the last day of the excluded stretch.",
    "A4": "A restart (s.18/s.19) counts if made on or before the last day as it then stood, COVID exclusion included.",
    "A5": "s.6 disability must exist when the period would start; extension capped at 3 years from its end (s.8).",
    "A6": "COVID order applied to every proceeding; the balance is counted from 15.03.2020.",
}


def add_period(d: date, unit: str, n: int) -> date:
    if unit == "d":
        return d + timedelta(days=n)
    y = d.year + n
    day = min(d.day, calendar.monthrange(y, d.month)[1])
    return date(y, d.month, day)


def parse(s):
    return date.fromisoformat(s) if s else None


@dataclass
class Result:
    status: str                       # "decided" | "ask" | "invalid"
    last_day: date | None = None
    verdict: str | None = None        # in_time | late | open | expired
    margin_days: int | None = None    # >0 spare, <0 late
    reasons: list = field(default_factory=list)
    questions: list = field(default_factory=list)
    assumptions: set = field(default_factory=set)
    flags: set = field(default_factory=set)

    def to_dict(self):
        return {
            "status": self.status,
            "last_day": self.last_day.isoformat() if self.last_day else None,
            "verdict": self.verdict,
            "margin_days": self.margin_days,
            "reasons": self.reasons,
            "questions": self.questions,
            "assumptions": sorted(self.assumptions),
            "flags": sorted(self.flags),
        }


def covid_adjust(start: date, end: date, r: Result) -> date:
    """Apply the Supreme Court exclusion of 15.03.2020 to 28.02.2022."""
    if end < COVID_FROM or start > COVID_TO:
        return end
    r.assumptions.add("A6")
    if start >= COVID_FROM:
        # clock effectively starts after the window
        r.flags.add("covid")
        r.reasons.append("Period began inside 15.03.2020 to 28.02.2022, so it runs only from 01.03.2022.")
        return None  # caller recomputes from COVID_TO
    r.flags.add("covid")
    balance = (end - COVID_FROM).days + 1           # days left on 15.03.2020
    new_end = max(COVID_TO + timedelta(days=balance), COVID_FLOOR)
    r.reasons.append(
        f"Supreme Court order of 10.01.2022: {balance} days were left on 15.03.2020; "
        f"they run again from 01.03.2022 (at least 90 days), so the last day moves to {new_end:%d.%m.%Y}.")
    return new_end


def period_end(start: date, unit: str, n: int, r: Result) -> date:
    end = add_period(start, unit, n)
    adj = covid_adjust(start, end, r)
    if adj is None:  # started inside the window
        end2 = add_period(COVID_TO, unit, n)
        return max(end2, COVID_FLOOR)
    return adj


def next_working_day(d: date, holidays: set[date], r: Result) -> date:
    r.assumptions.add("A2")
    moved = d
    while moved.weekday() == 6 or moved in holidays:
        moved += timedelta(days=1)
    if moved != d:
        r.reasons.append(f"{d:%d.%m.%Y} is a {'Sunday' if d.weekday() == 6 else 'court holiday'}; "
                         f"s.4 lets it be filed on {moved:%d.%m.%Y}.")
    if moved.weekday() == 5:
        r.flags.add("saturday_last_day")
    return moved


def reckon(case: dict, holidays: set[date] | None = None) -> Result:
    holidays = holidays or set()
    r = Result(status="decided")
    r.assumptions.add("A1")

    art = str(case.get("article", "")).strip()
    if art not in ARTICLES:
        r.status = "invalid"
        r.reasons.append(f"Article {art!r} is outside the 16 articles PARISIMA covers.")
        return r
    unit, n, triggers, proc = ARTICLES[art]
    se = case.get("start_event") or {}
    if se.get("type") not in triggers:
        r.status = "invalid"
        r.reasons.append(f"Trigger {se.get('type')!r} does not start time under Article {art}.")
        return r

    start = parse(se.get("date"))
    if start is None:
        r.status = "ask"
        r.questions.append(f"On what date did this happen: {se.get('type').replace('_', ' ')}?")
    for q in case.get("missing_facts") or []:
        if q not in r.questions:
            r.questions.append(q)
    events = sorted(case.get("events") or [], key=lambda e: e.get("date") or "9999")
    for e in events:
        if e.get("type") not in EVENT_TYPES:
            r.status = "invalid"
            r.reasons.append(f"Unknown event type {e.get('type')!r}.")
            return r
        if e.get("date") is None:
            r.status = "ask"
            r.questions.append(f"On what date was the {e['type'].replace('_', ' ')}?")
        if e["type"] in {"prior_proceeding_wrong_court", "certified_copy_applied", "legal_disability"} \
                and e.get("end_date") is None and e.get("date") is not None:
            r.status = "ask"
            r.questions.append(f"When did the {e['type'].replace('_', ' ')} end?")
    if r.status == "ask":
        return r

    label = {"y": "years", "d": "days"}[unit]
    end = period_end(start, unit, n, r)
    r.reasons.insert(0, f"Article {art}: {n} {label} from {start:%d.%m.%Y} "
                        f"({se['type'].replace('_', ' ')}), first day excluded under s.12(1).")
    period_start = start

    for e in events:
        d = parse(e["date"])
        t = e["type"]
        if t in IGNORED:
            r.reasons.append(f"{d:%d.%m.%Y}: {t.replace('_', ' ')} does not count ({IGNORED[t]}).")
            continue
        if t in RESTARTS:
            if proc != "suit":
                r.reasons.append(f"{d:%d.%m.%Y}: {RESTARTS[t]} restarts do not apply to this {proc}.")
                continue
            if t == "part_payment_with_written_record" and art not in DEBT_ARTICLES:
                r.reasons.append(f"{d:%d.%m.%Y}: s.19 applies only to a debt or legacy; this payment does not restart time.")
                continue
            r.assumptions.add("A4")
            if d <= end:
                end = period_end(d, unit, n, r)
                period_start = d
                r.reasons.append(f"{d:%d.%m.%Y}: {t.replace('_', ' ')} before expiry; "
                                 f"{RESTARTS[t]} starts a fresh period, new last day {end:%d.%m.%Y}.")
            else:
                r.reasons.append(f"{d:%d.%m.%Y}: {t.replace('_', ' ')} came after the period had run out "
                                 f"on {end:%d.%m.%Y}; it cannot revive a barred claim.")
            continue
        ed = parse(e["end_date"])
        if t == "prior_proceeding_wrong_court":
            if proc == "appeal":
                r.reasons.append("s.14 exclusion is for suits and applications; ignored for this appeal.")
                continue
            if d > end:
                r.reasons.append(f"Earlier case filed {d:%d.%m.%Y}, after the last day; s.14 cannot help.")
                continue
            r.assumptions.add("A3")
            extra = (ed - d).days + 1
            end = end + timedelta(days=extra)
            r.reasons.append(f"{d:%d.%m.%Y} to {ed:%d.%m.%Y} spent in a court without jurisdiction: "
                             f"s.14 excludes {extra} days, last day {end:%d.%m.%Y}.")
        elif t == "certified_copy_applied":
            if proc != "appeal":
                r.reasons.append("Certified-copy time is excluded only for appeals; ignored.")
                continue
            if d > end:
                r.reasons.append(f"Copy applied for on {d:%d.%m.%Y}, after the period ran out; no exclusion.")
                continue
            r.assumptions.add("A3")
            extra = (ed - d).days + 1
            end = end + timedelta(days=extra)
            r.reasons.append(f"Certified copy applied {d:%d.%m.%Y}, ready {ed:%d.%m.%Y}: s.12(2) excludes "
                             f"{extra} days, last day {end:%d.%m.%Y}.")
        elif t == "legal_disability":
            if d > start:
                r.reasons.append("Disability began after time started; s.9 says time keeps running.")
                continue
            r.assumptions.add("A5")
            alt = period_end(ed, unit, min(n, 3) if unit == "y" else n, r)
            if alt > end:
                end = alt
                r.reasons.append(f"Plaintiff under disability until {ed:%d.%m.%Y}; s.6 and s.8 give until "
                                 f"{end:%d.%m.%Y}.")

    end = next_working_day(end, holidays, r)
    r.last_day = end

    filing = parse(case.get("filing_date"))
    asof = parse(case.get("as_of_date"))
    if filing:
        r.margin_days = (end - filing).days
        if filing <= end:
            r.verdict = "in_time"
            r.reasons.append(f"Filed {filing:%d.%m.%Y}: in time with {r.margin_days} days to spare.")
        else:
            r.verdict = "late"
            r.reasons.append(f"Filed {filing:%d.%m.%Y}: {-r.margin_days} days late.")
    elif asof:
        r.margin_days = (end - asof).days
        r.verdict = "open" if asof <= end else "expired"
        r.reasons.append(
            f"Not yet filed. As of {asof:%d.%m.%Y}: "
            + (f"{r.margin_days} days left." if asof <= end else f"time ran out {-r.margin_days} days ago."))
    if r.verdict in {"late", "expired"}:
        if proc == "suit":
            r.reasons.append("s.3: a late suit must be dismissed even if no one objects; "
                             "s.5 condonation is not available for suits.")
        else:
            r.reasons.append(f"s.3 bars it, but s.5 lets the court admit a late {proc} for sufficient cause.")
    if r.margin_days is not None and abs(r.margin_days) <= 7:
        r.flags.add("near_boundary")
    return r


if __name__ == "__main__":
    case = json.load(sys.stdin)
    print(json.dumps(reckon(case).to_dict(), indent=2))
