"""The Reckoner's article table, checked row by row against the Schedule of the Limitation Act, 1963.

OFFICIAL holds, for each of the 16 articles PARISIMA covers, the period and the event from which the period begins to run,
as printed in the Schedule (copy checked: the Act as published by the High Court of Tripura,
https://www.thc.nic.in/Central%20Governmental%20Acts/Limitation%20Act,%202019.pdf, on 13 Dec 2026).
Run: python test_schedule.py
"""
from reckoner import ARTICLES

# article: (proceeding, period unit, amount, events in the third column the Reckoner may start the clock from)
OFFICIAL = {
    "14":     ("suit", "y", 3, {"goods_delivered"}),                  # the date of the delivery of the goods
    "15":     ("suit", "y", 3, {"credit_period_expired"}),            # when the period of credit expires
    "18":     ("suit", "y", 3, {"work_done"}),                        # when the work is done
    "19":     ("suit", "y", 3, {"loan_made"}),                        # when the loan is made
    "21":     ("suit", "y", 3, {"loan_made"}),                        # when the loan is made
    "22":     ("suit", "y", 3, {"demand_made"}),                      # when the demand is made
    "52":     ("suit", "y", 3, {"rent_became_due"}),                  # when the arrears become due
    "54":     ("suit", "y", 3, {"date_fixed_for_performance", "refusal_noticed"}),  # date fixed, or notice of refusal
    "55":     ("suit", "y", 3, {"contract_broken"}),                  # when the contract is broken
    "59":     ("suit", "y", 3, {"facts_first_known"}),                # when the facts first become known
    "65":     ("suit", "y", 12, {"possession_became_adverse"}),       # when possession becomes adverse
    "113":    ("suit", "y", 3, {"right_to_sue_accrued"}),             # when the right to sue accrues
    "116(a)": ("appeal", "d", 90, {"decree_date"}),                   # appeal to a High Court: date of the decree or order
    "116(b)": ("appeal", "d", 30, {"decree_date"}),                   # appeal to any other court
    "123":    ("application", "d", 30, {"decree_date", "knowledge_of_decree"}),  # decree date, or knowledge if not served
    "137":    ("application", "y", 3, {"right_to_apply_accrued"}),    # when the right to apply accrues
}

bad = []
for art, (proc, unit, n, starts) in OFFICIAL.items():
    got = ARTICLES.get(art)
    if got is None:
        bad.append(f"{art}: missing from the Reckoner")
        continue
    g_unit, g_n, g_starts, g_proc = got
    if (g_unit, g_n) != (unit, n):
        bad.append(f"{art}: period {g_n}{g_unit}, the Act says {n}{unit}")
    if set(g_starts) != starts:
        bad.append(f"{art}: starts {sorted(g_starts)}, the Act allows {sorted(starts)}")
    if g_proc != proc:
        bad.append(f"{art}: proceeding {g_proc}, the Act's division says {proc}")
extra = set(ARTICLES) - set(OFFICIAL)
if extra:
    bad.append(f"articles in the Reckoner with no row here: {sorted(extra)}")
assert not bad, "\n".join(bad)
print(f"all {len(OFFICIAL)} articles match the Schedule: period, start of time and proceeding")
