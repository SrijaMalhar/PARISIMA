"""Generate gold-labelled PARISIMA case files (structure first, story second).

Each case file is sampled here, labelled by the Reckoner, and only then turned
into a client's story by a hosted model. Labels are therefore correct by
construction; the story writer is checked afterwards (every date must appear).

Usage: python gen_cases.py N --seed 7 --out data/gold_cases.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta

from reckoner import ARTICLES, reckon

LANGS = [("en", "English", 0.40), ("hi", "Hindi", 0.12), ("kn", "Kannada", 0.10), ("ta", "Tamil", 0.10),
         ("te", "Telugu", 0.10), ("mr", "Marathi", 0.09), ("bn", "Bengali", 0.09)]

SCENES = {
    "14": "a supplier sold and delivered goods with no credit period agreed; the buyer never paid",
    "15": "goods were sold on a fixed credit period (for example 60 or 90 days); the buyer did not pay when it ended",
    "18": "a contractor or professional finished work at the client's request with no payment date fixed; the client did not pay",
    "19": "a friend or relative lent money with no date fixed for repayment; it was never returned",
    "21": "money was lent under a written note saying it is payable on demand",
    "22": "money was deposited with a person or a cooperative society, repayable on demand; a demand was later made and refused",
    "52": "a landlord is owed arrears of rent for a shop or house",
    "54": "a buyer paid an advance under an agreement to sell a flat or plot; the seller did not complete the sale",
    "55": "a written contract (supply, service or construction) was broken and the other side suffered loss",
    "59": "a person learned that a sale deed or gift deed over their property was obtained by fraud and wants it cancelled",
    "65": "the owner of land or a house finds someone occupying it, claiming it openly against the owner",
    "113": "a loan with a FIXED repayment date was not repaid on that date (or another suit with no specific article)",
    "116(a)": "a party lost a civil suit decided by a district judge and wants to file a first appeal in the High Court",
    "116(b)": "a party lost a civil suit decided by a civil judge (junior division) and wants to appeal to the district court",
    "123": "a party learns that an ex parte decree was passed against them and wants it set aside",
    "137": "a party wants to apply to court for appointment of an arbitrator after the other side failed to appoint one",
}
CLAIMS = {"14": "unpaid price of goods delivered", "15": "unpaid price of goods sold on credit",
          "18": "unpaid charges for work done", "19": "recovery of money lent", "21": "recovery of loan payable on demand",
          "22": "return of money deposited", "52": "arrears of rent", "54": "specific performance of agreement to sell",
          "55": "compensation for breach of contract", "59": "cancellation of sale deed", "65": "possession of property on title",
          "113": "recovery of loan with fixed repayment date", "116(a)": "first appeal to High Court",
          "116(b)": "first appeal to district court", "123": "setting aside ex parte decree",
          "137": "application to appoint arbitrator"}
FIRST = ["Ravi", "Lakshmi", "Imran", "Priya", "Suresh", "Kavita", "Arjun", "Meena", "Joseph", "Farhan", "Deepa",
         "Gurpreet", "Anand", "Shalini", "Vikram", "Nandini", "Kiran", "Rohit", "Fatima", "Sanjay", "Asha", "Manoj",
         "Bhavna", "Prakash", "Harish", "Sunita", "Rahul", "Ayesha", "Gopal", "Rekha", "Naveen", "Tenzin", "Lalit"]
LAST = ["Iyer", "Kulkarni", "Shaikh", "Reddy", "Banerjee", "Patil", "Nair", "Gowda", "Sharma", "Singh", "Das",
        "Pillai", "Mehta", "Rao", "Chatterjee", "Khan", "Deshmukh", "Menon", "Yadav", "Joshi", "Naidu", "Bose"]
TOWNS = ["Hubballi", "Madurai", "Nagpur", "Guntur", "Siliguri", "Kozhikode", "Indore", "Mysuru", "Nashik",
         "Warangal", "Durgapur", "Tirunelveli", "Belagavi", "Aurangabad", "Vijayawada", "Bhopal", "Mangaluru"]
FIRM = ["Traders", "Enterprises", "Builders", "Textiles", "Agencies", "Electricals", "Steels", "Foods"]
EN_FORMATS = ["%-d %B %Y", "%d/%m/%Y", "%B %-d, %Y", "%-d{suf} of %B %Y", "%d.%m.%Y", "%-d{suf} %B %Y"]


def fmt(d: date, rng: random.Random, lang: str) -> str:
    if lang != "en":
        return d.strftime(rng.choice(["%d/%m/%Y", "%d.%m.%Y", "%d-%m-%Y"]))
    f = rng.choice(EN_FORMATS)
    suf = "th" if 11 <= d.day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(d.day % 10, "th")
    return d.strftime(f.replace("{suf}", suf))


def rand_date(rng, lo: date, hi: date) -> date:
    return lo + timedelta(days=rng.randint(0, max(0, (hi - lo).days)))


def last_day(case) -> date | None:
    r = reckon(case)
    return r.last_day


def sample(rng: random.Random, i: int) -> dict:
    art = rng.choice(list(ARTICLES))
    unit, n, triggers, proc = ARTICLES[art]
    trig = rng.choice(sorted(triggers))
    covid = rng.random() < 0.15
    if covid:
        lo, hi = (date(2017, 6, 1), date(2021, 12, 31)) if unit == "y" else (date(2019, 12, 1), date(2022, 1, 31))
    elif unit == "y" and n == 12:
        lo, hi = date(2010, 1, 1), date(2022, 12, 31)
    elif unit == "y":
        # keep the COVID share near the planned ~15-25%: draw outside the window's reach
        lo, hi = rng.choice([(date(2012, 1, 1), date(2017, 2, 28)), (date(2022, 3, 1), date(2025, 6, 30))])
    else:
        lo, hi = rng.choice([(date(2016, 1, 1), date(2019, 12, 31)), (date(2022, 3, 1), date(2026, 9, 30))])
    start = rand_date(rng, lo, hi)
    case = {"proceeding": proc, "article": art, "claim": CLAIMS[art],
            "start_event": {"type": trig, "date": start.isoformat()},
            "events": [], "filing_date": None, "as_of_date": None, "missing_facts": []}
    base_end = last_day(case)

    roll = rng.random()
    ev = None
    debt = art in {"14", "15", "18", "19", "21", "22", "52", "113"}
    if proc == "suit" and (debt or art in {"54", "65"} or roll >= 0.30):
        if roll < 0.20:
            kind = rng.choice(["early", "near", "late"])
            d = {"early": start + timedelta(days=rng.randint(60, 600)),
                 "near": base_end - timedelta(days=rng.randint(1, 30)),
                 "late": base_end + timedelta(days=rng.randint(1, 150))}[kind]
            ev = {"type": "acknowledgment_signed", "date": d, "end_date": None, "note": "signed letter admitting the claim"}
        elif roll < 0.30:
            ev = {"type": "acknowledgment_unsigned_or_oral", "date": rand_date(rng, start + timedelta(30), base_end),
                  "end_date": None, "note": "promised on phone to pay"}
        elif roll < 0.40 and debt:
            d = rng.choice([start + timedelta(days=rng.randint(60, 700)), base_end - timedelta(days=rng.randint(1, 40))])
            ev = {"type": "part_payment_with_written_record", "date": d, "end_date": None,
                  "note": "part payment with signed receipt"}
        elif roll < 0.45 and debt:
            ev = {"type": "part_payment_without_written_record", "date": rand_date(rng, start + timedelta(30), base_end),
                  "end_date": None, "note": "cash part payment, nothing in writing"}
        elif roll < 0.50:
            d = rand_date(rng, start + timedelta(60), base_end - timedelta(10))
            ev = {"type": "prior_proceeding_wrong_court", "date": d,
                  "end_date": d + timedelta(days=rng.randint(60, 500)), "note": "case returned for want of jurisdiction"}
        elif roll < 0.53:
            ev = {"type": "legal_disability", "date": start,
                  "end_date": start + timedelta(days=rng.randint(200, 2000)), "note": "plaintiff was a minor"}
    elif proc == "appeal" and roll < 0.45:
        d = start + timedelta(days=rng.randint(1, 20))
        ev = {"type": "certified_copy_applied", "date": d, "end_date": d + timedelta(days=rng.randint(5, 60)),
              "note": "applied for certified copy of decree"}
    if ev:
        ev = {k: (v.isoformat() if isinstance(v, date) else v) for k, v in ev.items()}
        case["events"] = [ev]

    L = last_day(case)
    latest_event = max([start] + [date.fromisoformat(e.get("end_date") or e["date"]) for e in case["events"]])
    span = 30 if unit == "d" else 400
    if rng.random() < 0.34:
        target = L + timedelta(days=rng.randint(-7, 7))
    else:
        target = L + timedelta(days=rng.randint(-span, span))
    target = max(target, latest_event + timedelta(days=rng.randint(1, 20)))
    TODAY = date(2026, 12, 11)
    target = min(target, TODAY)
    if latest_event >= TODAY:
        return sample(rng, i)  # cannot be told from the future; draw again
    if rng.random() < 0.6:
        case["filing_date"] = target.isoformat()
        asof = min(target + timedelta(days=rng.randint(0, 60)), TODAY)
    else:
        asof = min(target, TODAY)
        asof = max(asof, latest_event + timedelta(days=1))
    case["as_of_date"] = asof.isoformat()

    if rng.random() < 0.10:
        case["start_event"]["date"] = None
        case["missing_facts"] = [f"exact date: {trig.replace('_', ' ')}"]
    lang = rng.choices([l[0] for l in LANGS], weights=[l[2] for l in LANGS])[0]
    people = [f"{rng.choice(FIRST)} {rng.choice(LAST)}" for _ in range(2)]
    firm = f"{rng.choice(LAST)} {rng.choice(FIRM)}"
    amount = rng.choice([45_000, 1_20_000, 2_75_000, 6_50_000, 12_40_000, 38_00_000, 85_000])
    label = reckon(case).to_dict()
    dates = {}
    for key, val in [("start", case["start_event"]["date"])] + \
            [(f"event_{e['type']}", e["date"]) for e in case["events"]] + \
            [(f"event_{e['type']}_end", e["end_date"]) for e in case["events"] if e.get("end_date")] + \
            [("filing", case["filing_date"]), ("as_of", case["as_of_date"])]:
        if val:
            dates[key] = fmt(date.fromisoformat(val), rng, lang)
    return {"id": f"pg{i:05d}", "lang": lang, "scene": SCENES[art], "people": people, "firm": firm,
            "town": rng.choice(TOWNS), "amount_inr": amount, "date_strings": dates, "case": case, "label": label}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default="data/gold_cases.jsonl")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    rows = [sample(rng, i) for i in range(a.n)]
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print("articles", dict(Counter(r["case"]["article"] for r in rows)))
    print("langs", dict(Counter(r["lang"] for r in rows)))
    print("status", dict(Counter(r["label"]["status"] for r in rows)))
    print("verdicts", dict(Counter(r["label"]["verdict"] for r in rows)))
    print("flags", dict(Counter(f for r in rows for f in r["label"]["flags"])))
    print("events", dict(Counter(e["type"] for r in rows for e in r["case"]["events"])))


if __name__ == "__main__":
    main()
