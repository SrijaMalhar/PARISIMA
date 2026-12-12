# Are PARISIMA's legal references right? Article by article, section by section

Checked 13 Dec 2026 against the text of the Limitation Act, 1963 (copy published by the High Court of Tripura, `thc.nic.in`) and, for the COVID-19 period, the Supreme Court's order of 10.01.2022 in Suo Motu WP(C) 3 of 2020. The article table is also checked by code on every push: `python test_schedule.py` fails if any period, start of time or proceeding in `reckoner.py` departs from the Schedule.

## The 16 Schedule articles

| Article | What it covers | Period in the Act | Time runs from (Act) | Reckoner | Match |
|---|---|---|---|---|---|
| 14 | Price of goods sold and delivered, no fixed credit | 3 years | date of delivery | 3 years from `goods_delivered` | yes |
| 15 | Price of goods, payable after a fixed credit period | 3 years | when the credit period expires | `credit_period_expired` | yes |
| 18 | Price of work done, no time for payment fixed | 3 years | when the work is done | `work_done` | yes |
| 19 | Money lent | 3 years | when the loan is made | `loan_made` | yes |
| 21 | Money lent, payable on demand | 3 years | when the loan is made | `loan_made` | yes |
| 22 | Money deposited, payable on demand | 3 years | when the demand is made | `demand_made` | yes |
| 52 | Arrears of rent | 3 years | when the arrears become due | `rent_became_due` | yes |
| 54 | Specific performance | 3 years | date fixed, or notice of refusal | either trigger | yes |
| 55 | Breach of contract (residual) | 3 years | when the contract is broken | `contract_broken` | yes, single breach only (see limits) |
| 59 | Cancelling an instrument or decree, rescinding a contract | 3 years | when the facts first become known | `facts_first_known` | yes |
| 65 | Possession of immovable property based on title | 12 years | when possession becomes adverse | `possession_became_adverse` | yes |
| 113 | Any suit not otherwise provided for | 3 years | when the right to sue accrues | `right_to_sue_accrued` | yes |
| 116(a) | Appeal under the CPC to a High Court | 90 days | date of the decree or order | 90 days from `decree_date` | yes |
| 116(b) | Appeal under the CPC to any other court | 30 days | date of the decree or order | 30 days from `decree_date` | yes |
| 123 | Setting aside an ex parte decree | 30 days | decree date, or knowledge if not duly served | either trigger | yes |
| 137 | Any other application | 3 years | when the right to apply accrues | `right_to_apply_accrued` | yes |

## The sections the engine applies

| Provision | What the Act says (paraphrased) | What the Reckoner does | Where the lawyer must still check |
|---|---|---|---|
| s.3 | A suit, appeal or application after the period is dismissed, even if limitation is not raised | Late suits are "late"; the note says the court must dismiss | |
| s.4 | If the period ends on a day the court is closed, file on the day it reopens | Moves a Sunday or a supplied holiday to the next working day | The court's own holiday calendar (assumption A2) |
| s.5 | Delay can be condoned for appeals and applications on sufficient cause, not for suits | The note offers s.5 only to appeals and applications (tested on all 112 late cases) | Whether the cause covers the whole delay |
| s.6, s.8 | A minor or person of unsound mind may sue within the same period after the disability ends, capped at 3 years | Extends from the end of the disability, capped | The disability existed when time would start (note lists it) |
| s.12(1) | The day from which the period runs is excluded | Always applied | |
| s.12(2) | For appeals, time needed to obtain a certified copy is excluded | Excludes the copy period | Only the time actually needed (note lists it) |
| s.14 | Time spent prosecuting the same matter in good faith in a court without jurisdiction is excluded | Excludes that stretch | Due diligence, good faith, same matter, same parties (note lists them) |
| s.18 | A written acknowledgment signed before expiry starts a fresh period | Restarts on a signed acknowledgment; an oral one never helps | Who signed and for what (note lists it) |
| s.19 | A part payment before expiry, acknowledged in the payer's writing, starts a fresh period | Restarts only with a written record | Payer is the person liable or their agent (note lists it) |
| SC order, 10.01.2022 | 15.03.2020 to 28.02.2022 excluded; at least 90 days from 01.03.2022 | Applied to every proceeding (assumption A6) | Courts have read the order in more than one way |

## Known simplifications (stated, not hidden)

- **Article 55, successive or continuing breaches:** the Act lets time run from each breach or from when a continuing breach ends; the engine models a single breach.
- **Article 19 vs 113 for fixed-date loans:** following the Delhi High Court line, a loan repayable on a fixed date is treated under Article 113 from that date (`docs/legal_checks_v2.md`).
- **Legal conditions the facts cannot prove:** s.14, s.18 and s.19 each require facts a case file cannot establish. The engine applies the event; the limitation note lists the statutory conditions for the lawyer to confirm.
- **Coverage:** 16 of the Schedule's 137 articles.
- **No practising lawyer has signed off yet.** `docs/lawyer_review_sheet.md` is the form for that review.
