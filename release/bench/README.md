---
license: cc-by-4.0
language: [en, hi, mr, ta, te, kn, bn]
task_categories: [text-generation]
tags: [legal, india, limitation-act, multilingual, benchmark, information-extraction]
pretty_name: PARISIMA-Bench
size_categories: [n<1K]
---

# PARISIMA-Bench: limitation deadlines for Indian civil cases

PARISIMA-Bench asks one question a lawyer must answer first in every civil matter: given a client's account, what is the last day to file under the Limitation Act, 1963, and is the case in time?

It has two parts.

| File | What it is |
|---|---|
| `parisima_bench_299.jsonl` | 299 client accounts in 7 languages, each with a gold case file and a gold label (last day and verdict) |
| `parisima_real_cases_24.json` | 24 real judgments (12 Supreme Court, 10 Delhi High Court, 2 Delhi trial courts) with the court's holding, dates and source; 21 have a client account written only from the judgment's facts |
| `parisima_bench_shifted_299.jsonl` | Metamorphic split: the same 299 accounts with every date moved by 400 to 2,400 days, written back in the same format and digits, gold recomputed by the engine (260 of 261 last days change) |
| `hosted_model_answers.jsonl` | The raw answers of 9 hosted models in two modes (5,382 answers), so every leaderboard number can be re-scored |

## How the 299 cases were made

Structure first, story second. A rule engine (the PARISIMA Reckoner) sampled each case file and computed its label, so every label is correct by construction. Qwen3.5-397B then wrote the client's account from the case file, and a case was kept only if every date appeared in the account exactly as written.

- Languages: English 129, Hindi 40, Tamil 28, Bengali 28, Telugu 25, Kannada 25, Marathi 24.
- Articles: 16 (14, 15, 18, 19, 21, 22, 52, 54, 55, 59, 65, 113, 116(a), 116(b), 123, 137).
- Labels: 88 in time, 61 late, 61 still open, 51 expired, 38 "ask" (a date the count needs is missing, so the right answer is to ask, not guess).
- Events that pause or restart the clock: 32 signed acknowledgments, 18 oral or unsigned promises (which must be ignored), 9 part payments with a written record, 11 without one (ignored), 19 certified-copy periods, 8 cases in a court without jurisdiction, 5 minors.
- 57 cases are affected by the Supreme Court's COVID-19 exclusion (15.03.2020 to 28.02.2022).

## Scoring

The headline metric is **exact last day** over all 299 cases. A failed or unparseable answer counts as wrong; on "ask" cases the answer is right only if it asks. Always guessing the most common verdict scores 29.4%. `score.py` and `analyze.py` in the PARISIMA repository implement scoring, plus two safety measures:

- **Dangerous errors**: answers that give the client more time than the law does.
- **Invented deadlines**: answers that give a date on an "ask" case.

## Leaderboard (exact last day, best of two modes)

| Model | Mode | Exact last day | Dangerous errors |
|---|---|---|---|
| DeepSeek V4 Flash | reads, engine counts | 58.2% | 0 |
| Qwen3.5-397B | computes itself | 49.8% | 12 |
| Nemotron SEA-LION 120B | computes itself | 44.1% | 26 |
| Gemma-4-31B | computes itself | 39.1% | 96 |
| GLM-5.3-flash | computes itself | 38.1% | 6 |
| Qwen SEA-LION v5 397B | computes itself | 36.8% | 17 |
| GLM-5.2 | reads, engine counts | 26.8% | 2 |
| Gemma-4-26B | computes itself | 18.1% | 30 |
| Qwen3.8-27B | computes itself | 5.7% | 5 |

Across the nine models, moving the date arithmetic from the model to the engine cut dangerous errors from 201 to 33.

## Real judgments

The Reckoner reaches the court's verdict in all 24 real cases, and the court's exact last day in 6 of the 8 judgments that state one (the other two differ by 1 and 2 days from the courts' own day-counting; same verdicts). The cases are listed with their citations and a link to each judgment or a report of it.

## Limits

The accounts are synthetic, written by a model from verified facts; real accounts are messier. The engine covers 16 of the Schedule's 137 articles and models court holidays as Sundays only. The COVID-19 order is read as the Delhi High Court read it in Anupam Gupta v. Hershit Kumar Gupta (2026); some courts have read it as a flat 90 days. Nothing here is legal advice.

## Citation

Srija Malhar, *PARISIMA-Bench: limitation deadlines for Indian civil cases*, 2026. Built for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.

## Real judgments as model inputs

`real_accounts.jsonl` holds 21 client accounts written only from the facts of real Supreme Court and Delhi High Court judgments, with the court's verdict and, where the court stated it, the court's last day. The PARISIMA Reckoner reaches the court's verdict in 13 of 13 judgments and the court's last day in 6 of 6; these 10 accounts test the reader on the same cases.

## Leakage

All 3,317 rows of the two PARISIMA training sets were checked against these 299 accounts: 0 identical accounts and no training account with more than 20% of its word 8-grams in the benchmark ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).
