# Candidate readers against the released one

Two readers were trained with Adaption AutoScientist on 15 Dec 2026 to try to beat the released 1,927-row reader:

- **cand-hard-plus**: the 1,927 verified rows plus 993 harder ones (distractor dates, month-only mentions, missing start dates), 2,920 rows in all. AutoScientist judged win rate against the base: **77.8%**.
- **cand-gated**: the same 1,927 rows with Adaption's Adaptive Data rewrites kept only where the Reckoner confirms the rewrite did not change the article or the outcome. Judged win rate: **83.7%**.

Both lost badly on the real measure. AutoScientist's own hyperparameter search chose 1 epoch at a learning rate of 1e-5 with LoRA r 16 for both, against 3 epochs at 1e-4 and r 32 for the released reader, so both are undertrained: they write valid JSON but pick the wrong Schedule article. This is the same lesson as the Adaptive Data ablation: a judged win rate is a preference, not legal accuracy, and only the deterministic engine's exact last day decides what a client is told. Neither candidate was released.

Same prompt, greedy decoding, Kaggle T4 for every row (`eval/parisima_candidates_kaggle.ipynb`), scored by `eval/score_candidates.py`.

| Reader | Bench 299 exact | 95% interval | Hard 300 exact | 95% interval | Guard on Hard: given / right | Real 23: verdict | Real 23: exact |
|---|---|---|---|---|---|---|---|
| parisima-1927 | 298 of 299 (99.7%) | 98.1 to 99.9 | 224 of 300 (74.7%) | 69.5 to 79.3 | 205 / 194 | 8 of 23 | 4 of 23 |
| cand-hard-plus | 2 of 299 (0.7%) | 0.2 to 2.4 | 6 of 300 (2.0%) | 0.9 to 4.3 | 4 / 3 | 0 of 23 | 0 of 23 |
| cand-gated | 72 of 299 (24.1%) | 19.6 to 29.2 | 58 of 300 (19.3%) | 15.3 to 24.2 | 54 / 45 | 3 of 23 | 3 of 23 |

Exact McNemar against the released reader (cases only one of the two got right):

- cand-hard-plus, bench299: 0 only this one, 296 only the released reader, p = 1.6e-89
- cand-hard-plus, hard300: 2 only this one, 220 only the released reader, p = 7.3e-63
- cand-gated, bench299: 0 only this one, 226 only the released reader, p = 1.9e-68
- cand-gated, hard300: 10 only this one, 176 only the released reader, p = 2.3e-40
