"""Property tests for the Reckoner: legal rules that must hold for every case, checked on
thousands of randomly generated case files (seeded, so the run is reproducible).

Run: python test_properties.py
"""
import random
from datetime import date, timedelta
from reckoner import ARTICLES, DEBT_ARTICLES, COVID_FROM, reckon

R = random.Random(20261212)
N = 4000


def rand_date(lo=date(2005, 1, 1), hi=date(2026, 6, 30)):
    return lo + timedelta(days=R.randrange((hi - lo).days))


def base_case(article=None):
    art = article or R.choice(list(ARTICLES))
    unit, n, triggers, proc = ARTICLES[art]
    start = rand_date()
    return {"proceeding": proc, "article": art, "claim": "", "start_event": {"type": R.choice(sorted(triggers)), "date": start.isoformat()},
            "events": [], "filing_date": None, "as_of_date": date(2026, 12, 11).isoformat(), "missing_facts": []}


def with_filing(c, d):
    c = dict(c); c["filing_date"] = d.isoformat(); c["as_of_date"] = d.isoformat(); return c


def run():
    fails = {}
    def check(name, ok, info):
        if not ok:
            fails.setdefault(name, info)

    for _ in range(N):
        c = base_case()
        res = reckon(c)
        if res.status != "decided":
            check("decided when every date is known", False, c); continue
        last = res.last_day
        # P1: filing on the last day is in time; one day later is late (unless that day is a Sunday-shift edge)
        check("filing on the last day is in time", reckon(with_filing(c, last)).verdict == "in_time", c)
        check("filing the day after the last day is late", reckon(with_filing(c, last + timedelta(days=1))).verdict == "late", c)
        # P2: the last day is never a Sunday (s.4)
        check("last day is never a Sunday", last.weekday() != 6, (c, last))
        # P3: the last day is never earlier than start + the bare period
        unit, n, _, _ = ARTICLES[c["article"]]
        s = date.fromisoformat(c["start_event"]["date"])
        bare = s + timedelta(days=n) if unit == "d" else date(s.year + n, s.month, min(s.day, 28))
        check("exclusions never shorten the period", last >= bare, (c, last, bare))
        # P4: an unsigned or oral acknowledgment never changes anything
        d_ev = s + timedelta(days=R.randrange(1, 300))
        c2 = dict(c); c2["events"] = [{"type": "acknowledgment_unsigned_or_oral", "date": d_ev.isoformat(), "end_date": None, "note": ""}]
        check("an oral or unsigned acknowledgment is ignored", reckon(c2).last_day == last, c2)
        c3 = dict(c); c3["events"] = [{"type": "part_payment_without_written_record", "date": d_ev.isoformat(), "end_date": None, "note": ""}]
        check("a part payment with nothing in writing is ignored", reckon(c3).last_day == last, c3)
        # P5: a signed acknowledgment before expiry never makes the last day earlier
        if d_ev < last:
            c4 = dict(c); c4["events"] = [{"type": "acknowledgment_signed", "date": d_ev.isoformat(), "end_date": None, "note": ""}]
            r4 = reckon(c4)
            check("a signed acknowledgment never shortens time", r4.status != "decided" or r4.last_day >= last, (c4, r4.last_day, last))
        # P6: a signed acknowledgment after expiry changes nothing
        late_ev = last + timedelta(days=R.randrange(1, 400))
        c5 = dict(c); c5["events"] = [{"type": "acknowledgment_signed", "date": late_ev.isoformat(), "end_date": None, "note": ""}]
        check("an acknowledgment after expiry revives nothing", reckon(c5).last_day == last, c5)
        # P7: a missing start date makes the engine ask, never guess
        c6 = dict(c); c6["start_event"] = {"type": c["start_event"]["type"], "date": None}
        check("a missing start date makes it ask", reckon(c6).status == "ask", c6)
        # P8: periods that ended before 15.03.2020 are untouched by the COVID order
        if bare < COVID_FROM - timedelta(days=7):
            check("COVID order leaves earlier deadlines alone", "covid" not in res.flags, c)
        # P9: deterministic
        check("same input, same answer", reckon(c).to_dict() == res.to_dict(), c)
    names = ["decided when every date is known", "filing on the last day is in time", "filing the day after the last day is late",
             "last day is never a Sunday", "exclusions never shorten the period", "an oral or unsigned acknowledgment is ignored",
             "a part payment with nothing in writing is ignored", "a signed acknowledgment never shortens time",
             "an acknowledgment after expiry revives nothing", "a missing start date makes it ask",
             "COVID order leaves earlier deadlines alone", "same input, same answer"]
    for nm in names:
        print(("FAIL " if nm in fails else "ok   ") + nm + (f"  e.g. {fails[nm]}" if nm in fails else ""))
    print(f"{len(names) - len(fails)}/{len(names)} properties hold on {N} random case files")
    return not fails


if __name__ == "__main__":
    raise SystemExit(0 if run() else 1)
