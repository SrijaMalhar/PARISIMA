# Decontamination audit: every training row against the 299 test cases

Run on 13 Dec 2026 over the full published training files, not a sample:
`Srija9632/adaption-indian-civil-case-extraction` (1,390 rows) and `Srija9632/adaption-indian-civil-dispute-extraction`
(1,927 rows), 3,317 rows in all, against `data/test_299.jsonl`.

| Check | 1,390-row set | 1,927-row set |
|---|---|---|
| Client account identical to a test account (after Unicode and whitespace normalisation) | 0 | 0 |
| Largest share of a training account's word 8-grams found in any test account | 15.8% | 15.8% |
| Training accounts with more than 20% of their 8-grams in the test set | 0 | 0 |
| Training accounts with more than 50% of their 8-grams in the test set | 0 | 0 |
| Case file identical to a test case file | 5 rows (4 test ids) | 9 rows (the same 4 ids) |

**The identical case files are not leaks.** All four test cases (pj00144, pj00207, pj00396, pj00690) are "ask" cases: the
start date is missing, so the case file is only an article, a trigger with no date and today's date, for example
Article 65 with `possession_became_adverse` and no date. The generator produces that same skeleton for unrelated
disputes, and the same four skeletons already repeat inside the 3,000 gold cases. The accounts behind them share no
account text with the test set (0 identical accounts, at most 15.8% of 8-grams, which is common phrasing such as
"I sent a legal notice"). The gold answer for these cases is "ask", which the model can only earn by noticing that the
date is absent from the account in front of it.

Together with the earlier check (200 training rows traced back to their source case ids, none in the test set), this
covers every published training row.
