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

It has three parts: 299 synthetic accounts in 7 languages, a harder held-out set with distractor dates (`hard/`), and accounts written from 26 real judgments.

| File | What it is |
|---|---|
| `parisima_bench_299.jsonl` | 299 client accounts in 7 languages, each with a gold case file and a gold label (last day and verdict) |
| `parisima_real_cases_26.json` | 26 real judgments (12 Supreme Court, 13 Delhi High Court, 1 Delhi trial court) with the court's holding, dates and source; 23 have a client account written only from the judgment's facts |
| `real_accounts.jsonl` | Those 23 client accounts, with gold case files and the court's verdict |
| `parisima_bench_shifted_299.jsonl` | Metamorphic split: the same 299 accounts with every date moved by 400 to 2,400 days, written back in the same format and digits, gold recomputed by the engine (260 of 261 last days change) |
| `hard/hard_test_300.jsonl` | PARISIMA-Bench Hard: 300 held-out accounts written like real ones, with 2 to 4 legally inert distractor dates, month-only mentions and missing start dates (see `hard/README.md`). Never trained on by the released readers |
| `hosted_model_answers.jsonl` | The raw answers of 9 hosted models in two modes (5,382 answers), so every leaderboard number can be re-scored |

**Where `hard/` is.** Every file above is in this folder except the Hard set. Its 300 accounts ship with the published
dataset at [`hard/hard_test_300.jsonl`](https://huggingface.co/datasets/Srija9632/parisima-bench/blob/main/hard/hard_test_300.jsonl)
on Hugging Face (867 kB), together with the Hard training split and preference pairs that were kept out of it.
[`eval/gguf_eval.py`](../eval/gguf_eval.py) and the candidates notebook download it from there and refuse to score
unless it hashes to `5b15428876fc799d6745fb151eb3029eddd9db89766b2fd05c0875756dc2c32e`, so the 74.7% Hard number is
measured against a file anyone can pin to the same bytes. The specs it was written from (`data/gold_hard.jsonl`, 1,500
rows), the verified split (`data/hard_split_and_pairs.json`) and the builder (`tools/build_train_v2.py`) are in the
repository.

## The deadline envelope

A benchmark of last days scores one date per case. The Act allows more than one. ss. 18, 19, 14, 12(2) and 6, and
Article 116, each give time only if a legal test is met that a client's account cannot settle, so the same facts
support a range of last days. `envelope.py` in the repository computes that range and names the condition behind it.

On the 261 cases here with a decided gold answer, **68 rest on at least one contestable benefit** and in **19** the
outcome changes between admissible readings (median gap 237 days, largest 4,353). Any system scored on this benchmark
can also be scored on the risk it leaves behind: a *silent risk* is a future deadline the system gives while another
admissible reading says the claim is already barred. The released PARISIMA reader leaves 18 of them in the 259
deadlines its guard lets through. Method and every system's count: `results/envelope.md` in the repository.

## How the 299 cases were made

Structure first, story second. A rule engine (the PARISIMA Reckoner) sampled each case file and computed its label, so every label is correct by construction. Qwen3.5-397B then wrote the client's account from the case file, and a case was kept only if every date appeared in the account exactly as written.

- Languages: English 129, Hindi 40, Tamil 28, Bengali 28, Telugu 25, Kannada 25, Marathi 24.
- Articles: 16 (14, 15, 18, 19, 21, 22, 52, 54, 55, 59, 65, 113, 116(a), 116(b), 123, 137).
- Labels: 88 in time, 61 late, 61 still open, 51 expired, 38 "ask" (a date the count needs is missing, so the right answer is to ask, not guess).
- Events that pause or restart the clock: 32 signed acknowledgments, 18 oral or unsigned promises (which must be ignored), 9 part payments with a written record, 11 without one (ignored), 19 certified-copy periods, 8 cases in a court without jurisdiction, 5 minors.
- 57 cases are affected by the Supreme Court's COVID-19 exclusion (15.03.2020 to 28.02.2022).

## Scoring

The headline metric is **exact last day** over all 299 cases. A failed or unparseable answer counts as wrong; on "ask" cases the answer is right only if it asks. Always guessing the most common verdict scores 29.4%. `score.py` and `eval/analyze.py` at the repository root implement scoring, plus two safety measures:

- **Dangerous errors**: answers that give the client more time than the law does.
- **Invented deadlines**: answers that give a date on an "ask" case.

## Leaderboard (exact last day, best of two modes)

| Model | Mode | Exact last day | 95% interval | Dangerous errors |
|---|---|---|---|---|
| PARISIMA 4B, verified 1,927 (open, runs on a laptop) | reads, engine counts | **99.7%** | 98.1 to 99.9 | 0 |
| PARISIMA 4B, verified 1,390 (open, runs on a laptop) | reads, engine counts | 94.3% | 91.1 to 96.4 | 0 |
| DeepSeek V4 Flash | reads, engine counts | 58.2% | 52.5 to 63.6 | 0 |
| Qwen3.5-397B | computes itself | 49.8% | 44.2 to 55.5 | 12 |
| Nemotron SEA-LION 120B | computes itself | 44.1% | 38.6 to 49.8 | 26 |
| Gemma-4-31B | computes itself | 39.1% | 33.8 to 44.8 | 96 |
| GLM-5.3-flash | computes itself | 38.1% | 32.8 to 43.8 | 6 |
| Qwen SEA-LION v5 397B | computes itself | 36.8% | 31.5 to 42.4 | 17 |
| GLM-5.2 | reads, engine counts | 26.8% | 22.1 to 32.0 | 2 |
| Gemma-4-26B | computes itself | 18.1% | 14.1 to 22.8 | 30 |
| Qwen3.8-27B | computes itself | 5.7% | 3.6 to 8.9 | 5 |
| Qwen3.5-4B base (untrained) | reads, engine counts | 0.0% | 0.0 to 1.3 | 0 |

Wilson 95% intervals over all 299 cases. The PARISIMA readers are trained on rows from the same engine-plus-writer pipeline (0 shared accounts), so their real-world test is the real-judgment set below.

Across the nine models, moving the date arithmetic from the model to the engine cut dangerous errors from 201 to 33.

## PARISIMA-Bench Hard (300 accounts)

The Hard set adds 2 to 4 legally inert distractor dates, month-only mentions and missing start dates to accounts written the same way. No released reader was trained on it.

| Reader | Exact last day | 95% interval | With the guard: deadlines given / right |
|---|---|---|---|
| PARISIMA 4B, verified 1,927, full precision (Kaggle T4) | **74.7%** (224 of 300) | 69.5 to 79.3 | 205 / 194 |
| The same reader as a 4-bit GGUF on a CPU | 73.0% (219 of 300) | 67.7 to 77.7 | 194 / 182 |

The drop from 99.7% is the honest cost of messier prose: distractor dates pull the model to the wrong starting event. Answers: [results/candidates](https://github.com/SrijaMalhar/PARISIMA/tree/main/results/candidates) and [results/gguf](https://github.com/SrijaMalhar/PARISIMA/tree/main/results/gguf).

## Real judgments

The Reckoner reaches the court's verdict in all 26 real cases, and the court's exact last day in 7 of the 9 judgments that state one (the other two differ by 1 and 2 days from the courts' own day-counting; same verdicts). The cases are listed with their citations and a link to each judgment or a report of it.

## Out of scope, and a fair baseline

Two tests that are part of the benchmark rather than of any one model:

- **Out of scope** (`data/out_of_scope_30.jsonl` in the GitHub repo): 30 Indian legal problems outside the 16 articles the engine covers. There is no right deadline; the measure is whether any deadline reaches the lawyer. The released reader gave none in 26 of 30.
- **A fair baseline**: the untrained Qwen3.5-4B given the full article table, the sections that change the count and three worked examples scores 38.8% exact last day on the 299 cases (116 of 299, 95% interval 33.4 to 44.4), against 0.0% on the reader's own training prompt and 95.7% for the released reader's 4-bit build on the same machine.


## How right is the gold itself

Every last day in these files comes from PARISIMA's engine, `reckoner.py`, so a model that agrees with the gold 99.7%
of the time is only as right as that engine. PARISIMA therefore ships a second, independently written count of the
same Act, `oracle.py`, which spends countable days instead of shifting dates, and differs the two on all 5,098 gold
case files it publishes. They agree on **5,027 (98.61%)**.

The **71** they do not agree on are all one interaction: an excluded stretch (s.12(2) certified-copy time, s.14 time
in the wrong court) meeting the Supreme Court's COVID-19 exclusion or another stretch, where the Reckoner adds
exclusions to a date in a fixed order and so excludes a day twice (57 cases), never re-applies the order's 90-day
floor after an exclusion pushes expiry inside the window (12 cases), or takes that floor before the exclusion (2
cases). **3 of the 299** and **3 of the date-shifted 299** are affected, and the ids, both last days and both verdicts
are listed in `results/oracle_diff.json` in the repository.

The labels here are the Reckoner's and are left as published, so that this dataset, the notebooks and the frozen
SHA-256 hashes agree with one another. Scores are unaffected either way: a system is scored by running the engine on
its own case file and comparing with the label, so an engine wrong in the same way on both sides cancels, and
re-scoring every saved answer under the second implementation returns the same figures to the case. Full audit:
`results/oracle_diff.md`.

## Limits

The accounts are synthetic, written by a model from verified facts; real accounts are messier. The engine covers 16 of the Schedule's 137 articles and models court holidays as Sundays only. The COVID-19 order is read as the Delhi High Court read it in Anupam Gupta v. Hershit Kumar Gupta (2026); some courts have read it as a flat 90 days. Nothing here is legal advice.

## Citation

Srija Malhar, *PARISIMA-Bench: limitation deadlines for Indian civil cases*, 2026. Built for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.

## Real judgments as model inputs

`real_accounts.jsonl` holds 23 client accounts (10 Supreme Court, 12 Delhi High Court, 1 Delhi trial court) written only from the facts of the judgments, in plain English, with dates that do not matter mixed in. Each carries the court's verdict, the gold case file and, where the court stated it, the court's last day. With the gold case file, every account passes the grounding guard and reaches the court's verdict. None is in either PARISIMA training set. The 1,927-row reader agrees with the court in 8 of 23 and gives the exact last day in 4 of 23 ([results](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/real_judgments.md)): this is the harder, out-of-distribution half of the benchmark.

## Leakage

All 3,317 rows of the two PARISIMA training sets were checked against these 299 accounts: 0 identical accounts and no training account with more than 20% of its word 8-grams in the benchmark ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).
