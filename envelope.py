"""The deadline envelope: every last day the Act allows on the same facts, not one.

A case file records that something happened. It cannot record that the event meets the Act's own conditions, and
those conditions are legal tests a client's account does not settle:

  s.18  an acknowledgment restarts time only if it was in writing and signed by the party liable
  s.19  a part payment restarts time only if the payment is recorded in the payer's own writing
  s.14  time in the wrong court is excluded only if the earlier case was prosecuted with due diligence and in good
        faith, in a court unable to entertain it
  s.12(2) the time to get a certified copy is excluded only where the copy was needed and duly applied for
  s.6   a disability extends time only if it existed when the period would have started
  Art. 116  an appeal gets 90 days to a High Court and 30 days to any other court

Each of those is a benefit that may not survive contact with the other side. `readings()` writes out every case file
the same facts allow once each benefit is taken away, keeps the ones that still pass the grounding guard against the
client's own words, and `envelope()` runs the Reckoner on each. The lawyer gets the earliest last day any admissible
reading gives (the one to work to), the latest (the one to argue for), and the gap between them in days.

    python envelope.py '<case file json>' '<the client's account>'

The removals only ever take time away, so the earliest day is the safe one: a deadline this early cannot be beaten by
an opponent arguing that the acknowledgment was never signed. The Reckoner is not touched; this reads it.
"""
import itertools, json, sys
from datetime import date

from guard import check
from reckoner import ARTICLES, reckon

# benefit -> (how the Act takes it away in a case file, why it may not hold)
DEMOTE = {
    "acknowledgment_signed": ("acknowledgment_unsigned_or_oral",
                              "s.18 needs a written acknowledgment signed by the party liable, before time ran out"),
    "part_payment_with_written_record": ("part_payment_without_written_record",
                                         "s.19 needs the payment recorded in the payer's own writing"),
}
DROP = {
    "prior_proceeding_wrong_court": "s.14 needs due diligence and good faith in a court unable to entertain the case",
    "certified_copy_applied": "s.12(2) excludes copy time only where the copy was needed and duly applied for",
    "legal_disability": "s.6 needs the disability to exist when the period would have started",
}
COURT_SWAP = {"116(a)": "116(b)", "116(b)": "116(a)"}
COURT_WHY = {"116(a)": "Article 116(a): 90 days, appeal to a High Court",
             "116(b)": "Article 116(b): 30 days, appeal to a court other than a High Court"}
MAX_EVENTS = 8          # 2**8 readings is already more than any real account produces


def _d(s):
    """A date the way an Indian court writes it."""
    try:
        return date.fromisoformat(s).strftime("%d.%m.%Y")
    except Exception:
        return str(s)


def _variants(case):
    """Every case file the same facts allow, with the reader's own reading first."""
    events = list(case.get("events") or [])
    switchable = [i for i, e in enumerate(events) if e.get("type") in DEMOTE or e.get("type") in DROP][:MAX_EVENTS]
    arts = [case.get("article")]
    if case.get("article") in COURT_SWAP:
        arts.append(COURT_SWAP[case["article"]])
    out = []
    for keep in itertools.product([True, False], repeat=len(switchable)):
        for art in arts:
            why, new_events, off = [], [], dict(zip(switchable, keep))
            for i, e in enumerate(events):
                if off.get(i, True):
                    new_events.append(e)
                    continue
                t = e["type"]
                if t in DEMOTE:
                    new_events.append(dict(e, type=DEMOTE[t][0]))
                    why.append(f"the {t.replace('_', ' ')} of {_d(e.get('date'))} is not relied on: {DEMOTE[t][1]}")
                else:
                    why.append(f"the {t.replace('_', ' ')} of {_d(e.get('date'))} is not relied on: {DROP[t]}")
            if art != case.get("article"):
                why.append(COURT_WHY[art])
            out.append((dict(case, article=art, events=new_events), why))
    return out


def readings(case, account=None):
    """The admissible readings: every variant that still passes the grounding guard against the account."""
    seen, out = set(), []
    for v, why in _variants(case):
        key = json.dumps(v, sort_keys=True, default=str)
        if key in seen:
            continue
        seen.add(key)
        if account is not None and not check(v, account)["ok"]:
            continue
        out.append((v, why))
    return out


def envelope(case, account=None, holidays=None):
    """Run the Reckoner on every admissible reading.

    Returns the earliest and latest last day, the gap in days, whether every reading agrees on the verdict, and the
    readings themselves. `status` is "decided" only when at least one reading decides.
    """
    rows = []
    for v, why in readings(case, account):
        r = reckon(v, holidays)
        if r.status != "decided" or r.last_day is None:
            continue
        rows.append({"article": v["article"], "last_day": r.last_day, "verdict": r.verdict,
                     "margin_days": r.margin_days, "given_up": why})
    if not rows:
        base = reckon(case, holidays)
        # no admissible reading: either the Reckoner does not decide, or the guard rejects every variant
        return {"status": "no_reading" if base.status == "decided" else base.status, "n_readings": 0, "earliest": None, "latest": None, "spread_days": None,
                "verdicts": [], "unanimous": None, "readings": [], "base": base.to_dict()}
    rows.sort(key=lambda x: x["last_day"])
    earliest, latest = rows[0], rows[-1]
    verdicts = sorted({r["verdict"] for r in rows})
    return {
        "status": "decided",
        "n_readings": len(rows),
        "earliest": earliest["last_day"].isoformat(),
        "latest": latest["last_day"].isoformat(),
        "spread_days": (latest["last_day"] - earliest["last_day"]).days,
        "verdicts": verdicts,
        "unanimous": len(verdicts) == 1,
        "worst_case": {"last_day": earliest["last_day"].isoformat(), "verdict": earliest["verdict"],
                       "article": earliest["article"], "given_up": earliest["given_up"]},
        "best_case": {"last_day": latest["last_day"].isoformat(), "verdict": latest["verdict"],
                      "article": latest["article"], "given_up": latest["given_up"]},
        "readings": [dict(r, last_day=r["last_day"].isoformat()) for r in rows],
    }


def lines(env):
    """The envelope as the lines a lawyer reads under the result."""
    if env["status"] != "decided":
        return ["No deadline: " + env["status"]]
    if env["n_readings"] == 1:
        return ["Every reading of these facts gives the same last day: " + env["earliest"] + "."]
    out = [f"Work to {env['earliest']}. That is the earliest last day any reading of these facts allows "
           f"({env['n_readings']} readings, {env['spread_days']} days between the earliest and the latest)."]
    if not env["unanimous"]:
        out.append("The readings do not agree on the outcome (" + ", ".join(env["verdicts"])
                   + "), so the case turns on the points below, not on the arithmetic.")
    for w in env["worst_case"]["given_up"]:
        out.append("  If this does not hold: " + w)
    if env["best_case"]["last_day"] != env["earliest"]:
        out.append(f"At best, if every point above holds, the last day is {env['best_case']['last_day']}.")
    return out


if __name__ == "__main__":
    # A case file as the first argument, or on standard input like reckoner.py
    # and oracle.py: `python envelope.py < case.json`, optionally with the
    # client's own account as the next argument so the guard can see it.
    if len(sys.argv) > 1:
        case, account = json.loads(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else None)
    else:
        case, account = json.load(sys.stdin), None
    env = envelope(case, account)
    print("\n".join(lines(env)))
    print()
    print(json.dumps({k: v for k, v in env.items() if k != "readings"}, indent=1, default=str))
