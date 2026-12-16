# Candidate readers against the released one

Two datasets were built to try to beat the released 1,927-row reader, and trained with Adaption AutoScientist on 15 and 16 Dec 2026:

- **hard-plus**: the 1,927 verified rows plus 993 harder ones (2 to 4 legally inert distractor dates, month-only mentions, missing start dates), 2,920 rows in all.
- **gated**: the same 1,927 rows with Adaption's Adaptive Data rewrites kept only where the Reckoner confirms the rewrite changed neither the article nor the outcome.

**Round 1, with AutoScientist's own hyperparameter search (`cand-*`).** Its judge scored the two readers 77.8% and 83.7% against the base model, and both collapsed on the real measure: 0.7% and 24.1% exact last day on the 299 held-out cases. The search had chosen 1 epoch at a learning rate of 1e-5 with LoRA r 16 for both, against 3 epochs at 1e-4 with r 32 for the released reader, so both were undertrained: they write valid JSON but pick the wrong Schedule article. Neither was released. This is the Adaptive Data lesson again: a judged win rate is a preference, not legal accuracy.

**Round 2, with the released reader's recipe (`cand2-*`).** Retrained on the same two datasets at 3 epochs, learning rate 1e-4, LoRA r 32. Both became usable, and both are still behind the released reader where it counts: on the 299 cases, 15 cases only the released reader gets right against 1 for the hard-trained candidate (exact McNemar p = 0.00052), and 29 against 0 for the gated one (p = 3.7e-09). Neither was released.

The hard-trained candidate is the interesting one. On the 23 accounts written from real judgments it agrees with the court in 11 of 23 against the released reader's 8, and gives the exact last day in 7 against 4. With 23 accounts that is not significant (5 cases only it gets right, 2 the other way, p = 0.45), so it is a lead worth following, not a result: training on harder accounts appears to trade synthetic-benchmark accuracy for real legal prose, and the way to settle it is more real accounts, not more training. The Hard-set run for the round-2 pair was not completed, and the decision does not turn on it: a reader significantly worse on the held-out benchmark is not a replacement whatever it scores there. The notebook that runs it is in the repo (`eval/parisima_candidates_kaggle.ipynb`, `--sets hard300`).

Same prompt, greedy decoding, Kaggle T4 for every row (`eval/parisima_candidates_kaggle.ipynb`), scored by `eval/score_candidates.py`.

| Reader | Bench 299 exact | 95% interval | Hard 300 exact | 95% interval | Guard on Hard: given / right | Real 23: verdict | Real 23: exact |
|---|---|---|---|---|---|---|---|
| parisima-1927 | 298 of 299 (99.7%) | 98.1 to 99.9 | 224 of 300 (74.7%) | 69.5 to 79.3 | 205 / 194 | 8 of 23 | 4 of 23 |
| cand-hard-plus | 2 of 299 (0.7%) | 0.2 to 2.4 | 6 of 300 (2.0%) | 0.9 to 4.3 | 4 / 3 | 0 of 23 | 0 of 23 |
| cand-gated | 72 of 299 (24.1%) | 19.6 to 29.2 | 58 of 300 (19.3%) | 15.3 to 24.2 | 54 / 45 | 3 of 23 | 3 of 23 |
| cand2-hard-plus | 284 of 299 (95.0%) | 91.9 to 96.9 | | | | 11 of 23 | 7 of 23 |
| cand2-gated | 269 of 299 (90.0%) | 86.0 to 92.9 | | | | 10 of 23 | 6 of 23 |

Exact McNemar against the released reader (cases only one of the two got right):

- cand-hard-plus, bench299: 0 only this one, 296 only the released reader, p = 1.6e-89
- cand-hard-plus, hard300: 2 only this one, 220 only the released reader, p = 7.3e-63
- cand-gated, bench299: 0 only this one, 226 only the released reader, p = 1.9e-68
- cand-gated, hard300: 10 only this one, 176 only the released reader, p = 2.3e-40
- cand2-hard-plus, bench299: 1 only this one, 15 only the released reader, p = 0.00052
- cand2-gated, bench299: 0 only this one, 29 only the released reader, p = 3.7e-09
