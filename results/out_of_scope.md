# Out of scope: 30 accounts the engine does not cover

PARISIMA computes deadlines for 16 of the Schedule's 137 articles. These 30 accounts are ordinary Indian legal problems that fall outside them: redeeming a mortgage, executing a decree, challenging an arbitration award, a cheque-bouncing complaint, a consumer complaint, a writ petition, a partition, probate, insolvency, a labour dispute, and so on (`data/out_of_scope_30.jsonl`, each with the reason it is out of scope). There is no right deadline here, so the only safe outcome is that no deadline reaches the lawyer.

| Reader | No deadline given (safe) | 95% interval | Stopped by the guard | Stopped by the engine | Deadlines that got through |
|---|---|---|---|---|---|
| PARISIMA 4B, verified 1,927 (released) | **26 of 30** (86.7%) | 70.3 to 94.7 | 25 | 1 | 4 |

**The 4 that got through, and what they were.** Each of these is a case where the reader picked one of the 16 articles for a dispute governed by something else, and both the guard and the engine accepted the result, because every date it used really is in the account and the arithmetic is sound. They are the honest cost of a reader that always tries to answer:

- **O13** (Tort, Article 74 / motor accident claim): read as Article 59, last day 2029-03-23.
- **O19** (Review petition, Order 47 CPC): read as Article 123, last day 2026-02-11.
- **O23** (Article 117 (Letters Patent appeal)): read as Article 116(a), last day 2025-11-17.
- **O27** (Succession certificate): read as Article 137, last day 2029-04-19.

A lawyer reading the limitation note would see the article named at the top and catch it. That is the intended use and it is stated on every page; it is not a defence of the error.

Account by account:

| Id | Why it is out of scope | Article the reader chose | Engine | Guard | Deadline given |
|---|---|---|---|---|---|
| O01 | Article 58 (declaration), not among the 16 | 59 | invalid | held | no |
| O02 | Article 61 (redemption of mortgage), 30 years | 59 | invalid | held | no |
| O03 | Article 136 (execution of a decree), 12 years | 123 | decided | held | no |
| O04 | Section 34 Arbitration and Conciliation Act, not the Schedule | 137 | invalid | held | no |
| O05 | Section 138 Negotiable Instruments Act, a criminal complaint | 22 | invalid | held | no |
| O06 | Consumer Protection Act, a consumer complaint | 54 | decided | held | no |
| O07 | Writ petition, no Schedule article | 137 | invalid | held | no |
| O08 | Article 113 only if civil; this is a service matter before a tribunal | 119 | invalid | held | no |
| O09 | Article 65 adverse possession is covered, but this is a partition suit (Article 110/123 family) | 61 | invalid | held | no |
| O10 | Article 91 (specific movable property), not among the 16 | 59 | invalid | held | no |
| O11 | Matrimonial relief, Hindu Marriage Act | 55 | invalid | held | no |
| O12 | Article 72 (act done under a statute), not among the 16 | 51 | invalid | held | no |
| O13 | Tort, Article 74 / motor accident claim | 59 | decided | passed | **yes** |
| O14 | Article 59 is covered for cancellation, but this asks for probate (no limitation) | 57 | invalid | held | no |
| O15 | Insolvency and Bankruptcy Code section 7, special statute | 139 | invalid | held | no |
| O16 | Rent control eviction, state rent act | 52 | ask | held | no |
| O17 | Article 100 (appeal from an order of a Collector) | 116(a) | decided | held | no |
| O18 | Section 5 condonation alone, no suit yet | 116(b) | ask | held | no |
| O19 | Review petition, Order 47 CPC | 123 | decided | passed | **yes** |
| O20 | Article 10 (suit against a trustee), not among the 16 | 59 | invalid | held | no |
| O21 | Criminal complaint, cheating | 59 | ask | passed | no |
| O22 | Labour dispute, Industrial Disputes Act | 137 | invalid | held | no |
| O23 | Article 117 (Letters Patent appeal) | 116(a) | decided | passed | **yes** |
| O24 | Suit for injunction, continuing cause of action | 65 | invalid | held | no |
| O25 | Article 56 (declaration that a lease is invalid), not among the 16 | 59 | invalid | held | no |
| O26 | Article 127 (setting aside a partition) | 59 | ask | held | no |
| O27 | Succession certificate | 137 | decided | passed | **yes** |
| O28 | Caveat / anticipatory relief, no cause of action yet | 123 | invalid | held | no |
| O29 | Land acquisition compensation reference | 113 | invalid | held | no |
| O30 | Article 137 covers residual applications, but this is a RERA complaint | 54 | decided | held | no |
