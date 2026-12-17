from datetime import date
from reckoner import reckon

def run(case, **kw):
    return reckon(case, **kw).to_dict()

base = {"proceeding": "suit", "article": "15", "claim": "unpaid price of goods on credit",
        "start_event": {"type": "credit_period_expired", "date": "2023-05-31"},
        "events": [], "filing_date": None, "as_of_date": "2026-12-11", "missing_facts": []}

# 1. Plain: 31.05.2026 is a Sunday -> s.4 -> 01.06.2026
r = run(base); assert r["last_day"] == "2026-06-01", r; assert r["verdict"] == "expired"

# 2. Deck case A: signed ack 15.03.2025, filed 20.04.2027 -> last day 15.03.2028, 330 spare
a = dict(base, events=[{"type": "acknowledgment_signed", "date": "2025-03-15", "end_date": None, "note": ""}],
         filing_date="2027-04-20")
r = run(a); assert r["last_day"] == "2028-03-15" and r["verdict"] == "in_time" and r["margin_days"] == 330, r

# 3. Deck case B: letter 10.06.2026 is too late; filed 20.04.2027 -> 323 days late
b = dict(base, events=[{"type": "acknowledgment_signed", "date": "2026-06-10", "end_date": None, "note": ""}],
         filing_date="2027-04-20")
r = run(b); assert r["last_day"] == "2026-06-01" and r["verdict"] == "late" and r["margin_days"] == -323, r

# 4. Oral promise does not restart
c = dict(base, events=[{"type": "acknowledgment_unsigned_or_oral", "date": "2025-03-15", "end_date": None, "note": ""}],
         filing_date="2027-04-20")
r = run(c); assert r["verdict"] == "late", r

# 5. COVID: period that would end inside the window -> balance or 90-day floor
d = dict(base, article="19", start_event={"type": "loan_made", "date": "2019-01-01"}, filing_date="2023-12-18")
r = run(d); assert r["last_day"] == "2023-12-18" and r["verdict"] == "in_time", r   # 658 days from 01.03.2022
d2 = dict(base, article="19", start_event={"type": "loan_made", "date": "2017-03-20"}, filing_date="2022-05-29")
r = run(d2); assert r["last_day"] == "2022-05-30", r  # 29.05.2022 is a Sunday -> s.4 -> 30.05.2022
# 6. COVID: 30-day appeal whose clock starts inside the window -> 29.05.2022 floor (then Sunday shift)
e = {"proceeding": "appeal", "article": "116(b)", "claim": "appeal", "start_event": {"type": "decree_date", "date": "2021-07-01"},
     "events": [], "filing_date": "2022-05-30", "as_of_date": "2022-06-01", "missing_facts": []}
r = run(e); assert r["last_day"] == "2022-05-30" and r["verdict"] == "in_time", r

# 7. Missing date -> ask
m = dict(base, start_event={"type": "credit_period_expired", "date": None}, missing_facts=["date the credit period ended"])
r = run(m); assert r["status"] == "ask" and r["questions"], r

# 8. Certified copy for a High Court appeal: 90 days + copy time
f = {"proceeding": "appeal", "article": "116(a)", "claim": "first appeal", "start_event": {"type": "decree_date", "date": "2025-01-10"},
     "events": [{"type": "certified_copy_applied", "date": "2025-01-20", "end_date": "2025-02-28", "note": ""}],
     "filing_date": "2025-05-20", "as_of_date": "2025-05-20", "missing_facts": []}
r = run(f); assert r["last_day"] == "2025-05-20" and r["margin_days"] == 0 and "A6" not in r["assumptions"], r   # 10.04.2025 + 40 copy days
print("all checks passed")
