"""Generate HARD gold-labelled PARISIMA cases: accounts written the way real judgments read.

The first training sets told the writer to put no dates in the account except the ones the Reckoner needs. Real
accounts are not like that: a client mentions the day the contract was signed, the invoice, the reminders, the
lawyer's notice, the resale to someone else, and often says "I am writing on the same day I filed". The reader then
has to pick the dates that matter and ignore the rest. On the client accounts written from real judgments the
trained reader agreed with the court in only 2 of 8, so this is the gap this generator closes.

Each case file is sampled and labelled by the Reckoner exactly as in gen_cases.py. Then 2 to 4 DISTRACTOR facts are
added. A distractor is a dated event that, by construction, does not change the deadline for that article:
it never touches the case file, so the gold label is unchanged. Distractors that could change the law for an
article (a demand for Article 22, a refusal for Article 54, a resale for Articles 54/59/65, a rejection letter for
Articles 113 and 137) are never used for that article.

Usage: python gen_hard.py N --seed 2026 --out data/gold_hard.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
from datetime import date, timedelta

import gen_cases
from gen_cases import fmt, sample

# (key, text, where): where = "before" the start event, or "after" it (and before today).
DISTRACTORS = {
    "contract_signed": ("the two sides signed the written agreement", "before"),
    "invoice_raised": ("the client sent a bill / invoice for the amount", "after"),
    "reminder_phone": ("the client called and sent a WhatsApp reminder asking for the money", "after"),
    "legal_notice": ("the client's lawyer sent a legal notice by registered post", "after"),
    "notice_ignored": ("the client checked the postal tracking: the notice was delivered, with no reply", "after"),
    "met_lawyer": ("the client first met a lawyer about the matter", "after"),
    "resale": ("the other side sold the same property to a third person", "after"),
    "trial_suit_filed": ("the original suit was filed in the trial court", "before"),
    "hearing_adjourned": ("a hearing in the trial court was adjourned", "before"),
    "summons_issued": ("the court issued summons, which the client says never reached them", "before"),
    "work_started": ("the work started", "before"),
    "mediation": ("a meeting with elders / a mediator was held, with no settlement and nothing signed", "after"),
}
NEVER = {  # distractors that could change the legal answer for that article
    "22": {"reminder_phone", "legal_notice", "notice_ignored"},   # a demand is the start event for Article 22
    "54": {"resale", "legal_notice", "notice_ignored", "mediation"},   # a refusal starts Article 54
    "59": {"resale", "met_lawyer"},                                # knowledge of fraud starts Article 59
    "65": {"resale"},
    "113": {"legal_notice", "notice_ignored", "mediation"},       # a rejection can be when the right to sue accrues
    "137": {"legal_notice", "notice_ignored", "mediation"},       # notice and refusal decide when the right to apply accrues
    "123": {"met_lawyer"},                                         # knowledge of the decree starts Article 123
}
FITS = {
    "suit": ["contract_signed", "invoice_raised", "reminder_phone", "legal_notice", "notice_ignored", "met_lawyer",
             "resale", "mediation", "work_started"],
    "appeal": ["trial_suit_filed", "hearing_adjourned", "met_lawyer"],
    "application": ["trial_suit_filed", "summons_issued", "contract_signed", "met_lawyer", "hearing_adjourned"],
}
VAGUE = ["around {my}, a relative advised the client to keep all papers in order",
         "in {my} the other side stopped answering the client's calls for a while",
         "in {my} the client changed their phone number and address"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def case_dates(case) -> set[str]:
    out = {case["start_event"]["date"], case["filing_date"], case["as_of_date"]}
    for e in case["events"]:
        out |= {e["date"], e.get("end_date")}
    return {d for d in out if d}


def harden(row: dict, rng: random.Random) -> dict | None:
    if not row["case"]["start_event"]["date"]:
        return None
    row = dict(row)
    # "I am writing on the same day I filed": the filing date is written once and today's date is that same day
    row["same_day"] = bool(row["case"]["filing_date"]) and rng.random() < 0.35
    if row["same_day"]:
        from reckoner import reckon
        row["case"] = dict(row["case"], as_of_date=row["case"]["filing_date"])
        row["date_strings"] = dict(row["date_strings"], as_of=row["date_strings"]["filing"])
        row["label"] = reckon(row["case"]).to_dict()
    c = row["case"]
    art, proc = c["article"], c["proceeding"]
    start, asof = date.fromisoformat(c["start_event"]["date"]), date.fromisoformat(c["as_of_date"])
    taken = case_dates(c)
    pool = [k for k in FITS[proc] if k not in NEVER.get(art, set())]
    if art not in {"54", "59", "65"}:
        pool = [k for k in pool if k != "resale"]
    if art not in {"18", "55", "113"}:
        pool = [k for k in pool if k != "work_started"]
    if art not in {"14", "15", "18", "52", "55"}:
        pool = [k for k in pool if k != "invoice_raised"]
    rng.shuffle(pool)
    extra = []
    for k in pool[: rng.randint(2, 4)]:
        text, where = DISTRACTORS[k]
        for _ in range(20):
            if where == "before":
                d = start - timedelta(days=rng.randint(20, 900))
            else:
                d = start + timedelta(days=rng.randint(5, max(6, (asof - start).days - 1)))
            if d.isoformat() not in taken and d < asof and d.year >= 1990:
                break
        else:
            continue
        taken.add(d.isoformat())
        extra.append({"key": k, "text": text, "date": d.isoformat(), "string": fmt(d, rng, row["lang"])})
    keys = {x["key"] for x in extra}
    if "notice_ignored" in keys:   # the tracking check only makes sense after the notice, a few weeks later
        notice = next((x for x in extra if x["key"] == "legal_notice"), None)
        tracked = next(x for x in extra if x["key"] == "notice_ignored")
        d = date.fromisoformat(notice["date"]) + timedelta(days=rng.randint(5, 40)) if notice else None
        if not d or d >= asof or d.isoformat() in taken:
            extra.remove(tracked)
        else:
            tracked.update(date=d.isoformat(), string=fmt(d, rng, row["lang"]))
    if len(extra) < 2:
        return None
    row["distractors"] = sorted(extra, key=lambda x: x["date"])
    # a month-year mention, with no day: real accounts are full of these and the reader must not turn them into dates
    span = (asof - start).days
    if rng.random() < 0.5 and span > 62:
        m = start + timedelta(days=rng.randint(31, span - 31))
        row["vague"] = rng.choice(VAGUE).format(my=f"{MONTHS[m.month - 1]} {m.year}")
    # about 1 in 10: the client cannot give the date the clock starts from, so the right answer is to ask
    if rng.random() < 0.10:
        from reckoner import reckon
        se = c["start_event"]
        row["case"] = dict(c, start_event={"type": se["type"], "date": None},
                           missing_facts=[f"exact date: {se['type'].replace('_', ' ')}"])
        row["date_strings"] = {k: v for k, v in row["date_strings"].items() if k != "start"}
        row["label"] = reckon(row["case"]).to_dict()
    row["id"] = "ph" + row["id"][2:]
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--en", type=float, default=0.55, help="share of English accounts (real judgments are in English)")
    ap.add_argument("--out", default="data/gold_hard.jsonl")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    rows, i = [], 0
    while len(rows) < a.n:
        r = sample(rng, 100000 + i)
        i += 1
        if rng.random() < a.en:
            r["lang"] = "en"
            # re-render the date strings in an English format
            keymap = {"start": r["case"]["start_event"]["date"], "filing": r["case"]["filing_date"],
                      "as_of": r["case"]["as_of_date"]}
            for e in r["case"]["events"]:
                keymap["event_" + e["type"]] = e["date"]
                if e.get("end_date"):
                    keymap["event_" + e["type"] + "_end"] = e["end_date"]
            r["date_strings"] = {k: fmt(date.fromisoformat(v), rng, "en") for k, v in keymap.items() if v}
        h = harden(r, rng)
        if h:
            rows.append(h)
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    from collections import Counter
    print("rows", len(rows))
    print("articles", dict(Counter(r["case"]["article"] for r in rows)))
    print("langs", dict(Counter(r["lang"] for r in rows)))
    print("status", dict(Counter(r["label"]["status"] for r in rows)))
    print("distractors", dict(Counter(d["key"] for r in rows for d in r["distractors"])))
    print("same day", sum(r["same_day"] for r in rows), "vague", sum("vague" in r for r in rows))


if __name__ == "__main__":
    main()
