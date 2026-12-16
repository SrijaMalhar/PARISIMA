# Candidate readers against the released one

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
