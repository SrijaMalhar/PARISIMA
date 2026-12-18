<div align="center">

<img src="assets/avadhi.svg" alt="Avadhi, the PARISIMA mascot: a small hourglass advocate in a black coat and white court bands, holding the Limitation Act" width="150" />

# PARISIMA <sub><sup>परिसीमा</sup></sub>

**Is it too late to go to court? An open 4B model that answers from the client's own words, in seven languages of India.**

The model reads. The law counts. No deadline without the facts.

[![CI](https://github.com/SrijaMalhar/PARISIMA/actions/workflows/ci.yml/badge.svg)](https://github.com/SrijaMalhar/PARISIMA/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-14213D.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![Qwen3.5-4B LoRA](https://img.shields.io/badge/model-Qwen3.5--4B%20LoRA-E9A23B)
![Runs offline](https://img.shields.io/badge/runs-offline%20on%20a%20CPU-2e7d32)
<br />
[![Hugging Face](https://img.shields.io/badge/%F0%9F%A4%97%20Hugging%20Face-model%20%C2%B7%20GGUF%20%C2%B7%20bench-ffcc4d)](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract)
[![Kaggle](https://img.shields.io/badge/Kaggle-model%20%C2%B7%20notebooks%20%C2%B7%20bench-20BEFF?logo=kaggle&logoColor=white)](https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e)
![Built with Adaption](https://img.shields.io/badge/built%20with-Adaption-6B4FBB)
![Languages](https://img.shields.io/badge/accounts%20in-EN%20%C2%B7%20HI%20%C2%B7%20MR%20%C2%B7%20TA%20%C2%B7%20TE%20%C2%B7%20KN%20%C2%B7%20BN-555)

**[Open the live demo](https://srijamalhar.github.io/PARISIMA/)** &nbsp;·&nbsp; [Mirror](https://huggingface.co/spaces/Srija9632/parisima) &nbsp;·&nbsp; [Model](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) &nbsp;·&nbsp; [Offline GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) &nbsp;·&nbsp; [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) &nbsp;·&nbsp; [Kaggle notebook](https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark) &nbsp;·&nbsp; [Video (78 s)](assets/parisima_video.mp4) &nbsp;·&nbsp; [For judges](#for-judges-the-five-criteria-and-where-to-check-each) &nbsp;·&nbsp; [Open the project](#open-the-project)

</div>

---

Every civil case in India must first clear the **Limitation Act, 1963**. File one day late and Section 3 makes the court dismiss the case, even if the other side never objects, and for a suit no court can forgive the delay. About 5 crore cases are pending in Indian courts, and the first question in each new one is the same: **is the clock still running?**

PARISIMA (परिसीमा, the Act's Hindi title) answers it from the client's own words. A small model reads the account and writes down the facts. A deterministic engine, the **Reckoner**, counts the days the way the Act does. A **grounding guard** refuses to give any deadline unless every date and the court named are really in the client's words. The lawyer gets the last day, every step of the count, and a note for the file.

<div align="center">
<img src="assets/demo.gif" alt="The PARISIMA demo stepping through real and example cases: a COVID-19 extension, certified-copy time, time spent in the wrong court, a signed acknowledgment, an oral promise that does not help, and a missing date where it asks instead of guessing" width="92%" />
<br /><sub>The demo runs the real Reckoner in your browser: 26 real Supreme Court and Delhi court cases, every step explained.</sub>
</div>

## In 60 seconds

1. **The problem.** Every Indian civil case must first clear the Limitation Act. A single wrong day ends the case, and about 5 crore cases are pending.
2. **Training works.** On 299 held-out accounts in 7 languages, the untrained Qwen3.5-4B gets the exact last day in **0 of 299**; PARISIMA 4B gets **298 of 299 (99.7%)**. The best of 9 large hosted models gets 58.2%.
3. **Real courts.** On 23 accounts written from real Supreme Court and Delhi judgments, never trained on, the verdict goes from **0 of 23 to 8 of 23**. That is the honest gap, and no real case was wrongly told "in time": every such answer was held for a lawyer ([why](#where-the-reader-fails-on-real-judgments)).
4. **Safe by design.** The model only reads; a rule engine that agrees with **26 of 26** real verdicts counts the days; a guard stops any deadline whose facts are not in the client's words. Offline on a laptop CPU, **245 of 245** deadlines it let through were right.
5. **The error accuracy cannot see.** The Act makes a deadline conditional on tests a client's account cannot settle (was the acknowledgment signed? was the earlier case filed in good faith?). [The deadline envelope](#the-deadline-envelope-every-last-day-the-act-allows-not-one) computes every last day the Act allows on the same facts: **68 of 261** held-out deadlines rest on a contestable benefit, **19** change outcome, and the released reader leaves **18 silent risks** a correct date hides. In **7 of the 26 real judgments** the parties litigated one of these conditions; the courts allowed the benefit in 3 and refused it in 4.
6. **Is the gold itself right?** Every benchmark assumes its own answers are correct. PARISIMA ships a [second, independent implementation](#two-counts-of-the-same-act-auditing-the-gold-itself) of the Limitation Act and compares the two on **5,098 gold case files**: they agree on **98.61%**, and all **71** disagreements are one interaction between two exclusions, named and worked. No published number moves, because the reader is scored on the facts it extracts, not on arithmetic it never does.
7. **Try it.** [Live demo](https://srijamalhar.github.io/PARISIMA/) · [78-second video](assets/parisima_video.mp4) · [Kaggle notebook](https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark) · [frozen benchmark hashes](results/bench_manifest.md) · [decisions log](docs/decisions.md) · `python tools/verify_numbers.py` recomputes the headline numbers from the saved answers in 5 seconds

## At a glance

| | |
|---|---|
| **Accuracy, all 299 test cases** (synthetic, held out) | Base Qwen3.5-4B: **0.0%** exact last day. PARISIMA 4B: **99.7%** (1,927 verified rows) and **94.3%** (1,390 verified rows). The trained model fixed 298 cases and broke 0 (exact McNemar p = 3.9e-90). Best of 9 large hosted models on the same 299: 58.2% (95% CI 52.5 to 63.6). All 38 "ask" cases answered by asking, in every language. |
| **Harder accounts** (Hard set, 300 cases) | Distractor dates, month-only mentions, missing start dates: **74.7%** exact (73.0% as a 4-bit CPU build). Guard: 205 given, 194 right. [Details](benchmark/README.md). |
| **Real judgments** (out of distribution) | 23 accounts from real courts, never trained on: verdict agrees in **8 of 23** (base: 0 of 23), exact last day 4 of 23. Filing date right in 22; what fails is the article. Guard held 14 of 23 back. [Details](#twenty-six-real-judgments). |
| **Accuracy, offline** | The same reader, 4-bit on a 4-thread CPU with no GPU, got the exact last day in 286 of all 299 accounts (95.7%, against 99.7% at full precision). With the guard it gave 245 deadlines and all 245 were right. |
| **Safety** | **0 dangerous errors** on all 299 (a deadline later than the law allows). With the guard: 258 of 258 deadlines correct, 2 held for a lawyer, 0 wrong deadlines reach the lawyer. (A second run of the same weights, scored in `results/candidates/`, gives 259 of 259; the difference is one case between two runs, not two scorers.) |
| **Why the split matters** | Same 9 hosted models, 299 cases: **201 → 33** dangerous errors (**−84%**) when they only read and the engine counts. |
| **The engine** | Agrees with **26 of 26** real verdicts and **7 of 9** exact last days (other two differ by 1 and 2 days); 12 of 12 legal properties on 4,000 random files; Python and JavaScript agree on 3,011 of 3,011. A second, independent count of the Act agrees on **5,027 of 5,098** (98.61%); all 71 disagreements named. |
| **The guard** | On 2,691 hosted-model answers: wrong deadlines **36 → 5**, dangerous ones **33 → 3**, correct files flagged **0 of 299**. |
| **Privacy** | One 2.74 GB file. The client's privileged account never leaves the lawyer's laptop. |
| **Scale** | Engine, guard and note together: **0.4 ms a case**, about 6 hours on one core for every pending case in India. |

<div align="center">
<img src="assets/offline_vs_hosted.png" alt="Bar chart, exact last day on all 299 benchmark accounts: PARISIMA 4B offline on a CPU 95.7%, DeepSeek V4 Flash 58.2%, Qwen3.5 397B 49.8%, Nemotron SEA-LION 120B 44.1%, Gemma 4 31B 39.1%, GLM 5.3 Flash 38.1%, Qwen SEA-LION v5 397B 36.8%, GLM 5.2 26.8%, Gemma 4 26B 18.1%, Qwen3.8 27B 5.7%" width="88%" />
</div>

> The chart is the 4-bit offline build, on all 299 cases. The same reader at full precision gets 99.7% (298 of 299, exact McNemar against the untrained base p = 3.9e-90), run in the public [Kaggle notebook](https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark). All 299 accounts are synthetic, written by the same pipeline as the training data; the out-of-distribution check is the [real judgments](#twenty-six-real-judgments).

## The demo, page by page

**[srijamalhar.github.io/PARISIMA](https://srijamalhar.github.io/PARISIMA/)** runs the real Reckoner in the browser:
no account, no key, no model to download, and nothing sent anywhere. Seven pages, every one of them built on the measured
answers in this repository. A [mirror on Hugging Face Spaces](https://huggingface.co/spaces/Srija9632/parisima) serves
the same page.

<table>
<tr>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#calc"><img src="assets/demo/calc.png" alt="The calculator: Article 19, loan made 25.10.2018, filed 09.10.2023, the verdict stamped IN TIME with 2 days to spare, a timeline showing the excluded COVID-19 period, and the three steps the engine took" /></a><br /><sub><b>1. Calculator.</b> Pick the kind of case, enter the dates, and the engine counts as you type.</sub></td>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#replay"><img src="assets/demo/replay.png" alt="Watch the model read: a Hindi client account with four dates highlighted, the case file PARISIMA 4B wrote next to the correct one, the grounding guard's checks all passing, and the last day 18.02.2026" /></a><br /><sub><b>2. Watch the model read.</b> The reader's real saved answer on a Hindi account, replayed in four steps: the client's words with each date it used, the case file it wrote against the correct one, the grounding guard's four checks, then the Reckoner's count.</sub></td>
</tr>
<tr>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#own"><img src="assets/demo/own.png" alt="Check your own: a client's account and a JSON case file side by side, with buttons to invent a date, send the appeal to the other court, or wait three years before filing" /></a><br /><sub><b>3. Check your own.</b> Paste any account and any case file, or start from a test account and break it.</sub></td>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#explorer"><img src="assets/demo/explorer.png" alt="Every test case: a grid of 299 accounts by 21 systems grouped by language, the two PARISIMA rows nearly solid green and the hosted models mostly pink, with per-language accuracy below" /></a><br /><sub><b>4. Every test case.</b> All 299 accounts against all 21 systems as one grid, grouped by language.</sub></td>
</tr>
<tr>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#results"><img src="assets/demo/results.png" alt="Results: dangerous errors fall from 201 to 33, a drop of 84 percent, with a bar for each of the nine hosted models computing the date itself against only reading it" /></a><br /><sub><b>5. Results.</b> The result the whole design rests on: the same nine hosted models on the same 299 cases make <b>201</b> dangerous errors when they compute the deadline and <b>33</b> when they only read and the engine counts.</sub></td>
<td width="50%"><a href="https://srijamalhar.github.io/PARISIMA/#real-j"><img src="assets/demo/real-j.png" alt="Real judgments: twenty-six real judgments, twenty-six matching verdicts, listed with court, year, what the court held, whether the engine agrees and the last day" /></a><br /><sub><b>6. Real judgments.</b> Twelve Supreme Court judgments, thirteen from the Delhi High Court and one trial court decision, each entered with the dates the judgment states.</sub></td>
</tr>
<tr>
<td width="50%" align="center"><a href="https://srijamalhar.github.io/PARISIMA/"><img width="270" src="assets/demo/phone.png" alt="The demo on a phone: the same calculator and verdict stamp laid out in one column" /></a><br /><sub><b>On a phone.</b> The same seven pages in one column, which is where a lawyer checking a date between hearings actually is.</sub></td>
<td width="50%"></td>
</tr>
</table>

## For judges: the five criteria, and where to check each

No account, key or install is needed for the demo, the engine or the tests.

| Criterion | What PARISIMA does | Where to check it |
|---|---|---|
| **Measurable improvement over baseline** | Exact last day, scored the same way for every system on fixed held-out cases. Base 0.0% → trained 99.7% on all 299 held-out cases (298 fixed, 0 broken, p = 3.9e-90); 9 hosted models on the same 299, best 58.2%, every score with a 95% interval. Out of distribution, on 23 accounts from real judgments: 8 of 23 verdicts, reported in full. | [Results](#results), [`results/real_judgments.md`](results/real_judgments.md), [Kaggle notebook](https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark) |
| **Quality and originality of the dataset** | Built backwards from a correct answer: the Reckoner labels every case file, then the account is written from it, and every date must appear in it character for character. Invented rows are audited, not trusted. And the labels themselves are audited: a second, independent implementation of the Act counts all 5,098 gold case files and agrees on 98.61%, with every one of the 71 disagreements named. | [Data](#data-structure-first-story-second), [`tools/verify_invented.py`](tools/verify_invented.py), [`results/invented_label_audit.md`](results/invented_label_audit.md), [Two counts of the same Act](#two-counts-of-the-same-act-auditing-the-gold-itself) |
| **Real-world impact** | The first question in every Indian civil matter, in the client's language, checked against 26 real judgments, with a note a lawyer can keep and an offline mode for privileged accounts. The deadline envelope adds what a lawyer actually needs: not one date, but the earliest date any reading of the Act allows, and the condition the case turns on. | [Live demo](https://srijamalhar.github.io/PARISIMA/), [Twenty-six real judgments](#twenty-six-real-judgments), [Deadline envelope](#the-deadline-envelope-every-last-day-the-act-allows-not-one), [Offline](#offline-the-reader-on-a-laptop-nothing-leaves-the-machine) |
| **Use of Adaptive Data, AutoScientist and Visualize** | Every Adaption tool used for a reason, and measured: an AI judge preferred the Adaptive Data model (89.1% vs 68.5%), and the Reckoner showed why that was the wrong call (rewrites changed the legal outcome in 35.8% of rows; 50.2% vs 94.3% exact); AutoScientist trained 21 runs, all listed, including a 2B to 120B size study; Forge reads the Act itself into training data. | [Adaptive Data](#adaptive-data-what-the-judge-missed-and-the-engine-caught), [Adaption, used for real](#adaption-used-for-real), [`docs/model_size_study.md`](docs/model_size_study.md) |
| **Open release and reproducibility** | Weights on Hugging Face and Kaggle, a 4-bit GGUF, both training sets, PARISIMA-Bench with every hosted-model answer, model cards, CI on every push, and one command per number. Two independent implementations of the statute are differed against each other on every push. | [Released openly](#released-openly), [Reproduce](#reproduce), [CI](https://github.com/SrijaMalhar/PARISIMA/actions), [`results/oracle_diff.md`](results/oracle_diff.md) |

## Architecture

<div align="center">
<img src="assets/pipeline.png" alt="The PARISIMA pipeline: the client's account goes to the 4B reader, the only model, which writes a case file; the grounding guard checks it against the account with no model; the Reckoner counts the days with no model; the lawyer gets the last day, the verdict and a note. If a check fails, no deadline is given and the lawyer is asked to confirm the named fact." width="100%" />
</div>

A 4B model only extracts facts; a plain-Python engine, the **Reckoner**, does every calculation; a **grounding guard** refuses any deadline whose dates are not in the client's own words. Same hosted model DeepSeek V4 Flash: **58.2%** exact last day as a reader feeding the engine, **47.5%** when it computed the date itself.

**Why this is hard.** 137 articles, periods from 10 days to 30 years; acknowledgments and part payments restart the clock (ss. 18, 19); time in the wrong court is excluded (s. 14); certified-copy time for appeals (s. 12); and 15.03.2020 to 28.02.2022 excluded by the Supreme Court. One wrong digit is a dismissed case.

## Data: structure first, story second

Every training and test case is built backwards from a correct answer:

1. `gen_cases.py` samples a case file (article, dates, events) and the Reckoner labels it. The label is correct by construction.
2. A hosted model (Qwen3.5-397B on Adaption) writes the client's account in one of 7 languages from that case file.
3. Every date in the case file must appear in the account character for character, or the row is thrown away. `check_rows.py` grades rows the same way.

**Languages, counted row by row.** 1,927-row set: English 757, Telugu 216, Hindi 207, Marathi 206, Tamil 195, Kannada 189, Bengali 157. 1,390-row set: English 545, Marathi 158, Telugu 157, Hindi 153, Tamil 137, Kannada 126, Bengali 114. Test set: English 129, Hindi 40, Tamil 28, Bengali 28, Telugu 25, Kannada 25, Marathi 24 (`python tools/language_counts.py`). The released readers, the benchmark and the demo all cover these **7 languages**.

`data/gold_cases_3000.jsonl` holds 3,000 gold case files with labels. The fixed test set is 299 of them (`data/test_ids_299.json`). The training sets (1,390 and 1,927 rows) were built from cases outside the test set.

**Leakage check, every row.** All 3,317 published training rows were compared with the 299 test accounts: 0 identical accounts, no training account with more than 20% of its word 8-grams in the test set (the highest is 15.8%), and the only identical case files are four dateless "ask" skeletons that repeat inside the gold set itself ([`results/decontamination_audit.md`](results/decontamination_audit.md)).

**Beyond the 7 languages.** Verified rows were also translated by Adaption Expand (22,631 rows in 8 more languages) and Invent wrote sets in all 22 Schedule languages. Neither went into a released reader: translated readers lost to the base model (17% to 33%, [`results/autoscientist_runs.md`](results/autoscientist_runs.md)) and invented labels failed the row checker.

## Results

### 9 hosted models on the 299 test cases (12 Dec 2026)

Headline metric: **exact last day**. A right verdict can come from a wrong date, so the date itself is scored. Every percentage is over all 299 cases, and a failed or unparseable answer counts as wrong. Best of two modes per model: *direct* means the model computes the deadline itself, *reader* means it extracts the case file and the Reckoner computes.

| Model | Best mode | Exact last day | 95% interval | Answers returned |
|---|---|---|---|---|
| DeepSeek V4 Flash | reader | **58.2%** | 52.5 to 63.6 | 273 / 299 |
| Qwen3.5-397B | direct | 49.8% | 44.2 to 55.5 | 254 / 299 |
| Nemotron SEA-LION 120B | direct | 44.1% | 38.6 to 49.8 | 209 / 299 |
| Gemma-4-31B | direct | 39.1% | 33.8 to 44.8 | 299 / 299 |
| GLM-5.3-flash | direct | 38.1% | 32.8 to 43.8 | 153 / 299 |
| Qwen SEA-LION v5 397B | direct | 36.8% | 31.5 to 42.4 | 179 / 299 |
| GLM-5.2 | reader | 26.8% | 22.1 to 32.0 | 186 / 299 |
| Gemma-4-26B | direct | 18.1% | 14.1 to 22.8 | 299 / 299 |
| Qwen3.8-27B | direct | 5.7% | 3.6 to 8.9 | 23 / 299 |

Intervals are Wilson 95% intervals over all 299 cases, the same as for the 4B models, recomputed from the raw answers by `python eval/hosted_ci.py` (which also checks every score above). Even the top of DeepSeek's interval (63.6%) is far below the bottom of the trained reader's (98.2%).

Label mix: 88 in_time, 61 late, 61 open, 51 expired, 38 ask. Always guessing the most common verdict scores 29.4%. Full numbers are in `results/baseline_bench299.json` and the method is in `results/README_baseline.txt`. The baseline cost about $25 of Adaption inference.

### Every article, not only the average

The released reader is right on the exact last day in **15 of the 16 Schedule articles** PARISIMA-Bench 299 covers, and picks the right article in **15 of 16** too. The single miss on Article 54 is one case where the start event was read as "notice refusal" instead of "specific-performance refusal". On the 300-case Hard set, with its distractor dates, the reader still picks the right article in **272 of 300**, which means its weakness there is reading the relevant date, not the legal classification. Full table for all three sets: [`results/per_article.md`](results/per_article.md).

| Article | What it is | Accounts | Exact last day |
|---|---|---|---|
| 14, 15, 18, 19, 22, 52, 55, 59, 65, 113, 116(a), 116(b), 123, 137 | 14 of the 16 covered articles | 230 | **230 of 230 (100%)** |
| **21** | Money lent on a demand | 16 | 16/16 (100%) |
| **54** | Specific performance of a contract | 20 | **19/20 (95%)** |

### Letting the engine count makes errors safer

Same 9 hosted models, same 299 cases: **201** dangerous errors when they compute the deadline themselves, **33** when they only read and the Reckoner counts. A dangerous error is a later last day than the law gives, or "in time" when the case is late.

| Model computes the deadline | Model reads, engine counts |
|---|---|---|
| Dangerous errors, all 9 models | 201 | **33** (−84%) |

Even when a hosted model picked the right article, computing the date itself gave the wrong last day in 14% (Nemotron) to 78% (Gemma-4-26B) of cases; Qwen3.5-397B was wrong in 34% and DeepSeek V4 Flash in 27%. When the model only reads, the main error left is choosing the wrong article, which is what the trained 4B reader is for. Full breakdown, including error causes and per-language accuracy: `results/analysis_hosted.json`.

### Twenty-six real judgments

`data/real_cases_v1.json` holds 26 published judgments: 12 of the Supreme Court of India, 13 of the Delhi High Court and 1 of a Delhi trial court, covering 11 of the 16 articles (17 found late, 9 in time), each entered with the dates in the judgment and a link to it. They include four insolvency applications under Article 137 (Gaurav Hargovindbhai Dave, 2019 and Vashdeo R. Bhojwani, 2019: late; Babulal Vardharji Gurjar, 2020: late; Punjab National Bank v. Vijay Sitaram Dandnaik, 2022: in time), a second appeal where the certified copy was applied for only after the 90 days had run (Babu Lal v. Kishan Lal, Delhi HC: no s.12(2) exclusion) and a COVID-19 extension to 11.10.2023 (Anupam Gupta v. Hershit Kumar Gupta, Delhi HC).

**The engine, given the court's facts:** the court's verdict in **26 of 26**. Nine judgments state an exact last day, and the Reckoner matches **7 of 9**. The two it misses are reported, not adjusted: in R.K. Goel v. MCD (Delhi HC, 2025) the court counted 606 days left on 15.03.2020 and reached 28.10.2023, while the Reckoner counts 608 (the Supreme Court's order excludes 15.03.2020 itself) and moves the Sunday 29.10.2023 to 30.10.2023 under s.4; in Anil Duggal v. NBCC (Delhi, 2023) the court ended the period on 12.06.2006, counting the day the work was completed, which s.12(1) excludes, so the Reckoner gives 13.06.2006. Both verdicts are the same as the court's.

**The reader, given the client's words.** For 23 of the judgments (10 Supreme Court, 12 Delhi High Court, 1 trial court) a client account was written only from the judgment's facts, in plain English, with dates that do not matter mixed in (`data/real_accounts.jsonl`). None of them is in either training set (checked text against all 3,317 rows), and R14 to R26 were added after the readers were trained. With the correct case file every account passes the guard and reaches the court's verdict, so the accounts are sound; the test is whether the reader can write that case file.

<!-- REALJUDGMENTS:START -->
| Reader (same prompt, greedy) | Verdict agrees with the court | 95% interval | Exact last day | Right article | Filing date read right | Held back by the guard | Wrong deadlines let through (later than the law) |
|---|---|---|---|---|---|---|---|
| Qwen3.5-4B base, untrained | 0 of 23 | 0.0 to 14.3 | 0 of 23 | 2 of 23 | 18 of 23 | 23 | 0 (0) |
| PARISIMA 4B, verified 1,390 | 7 of 23 | 15.6 to 50.9 | 5 of 23 | 11 of 23 | 22 of 23 | 15 | 4 (2) |
| **PARISIMA 4B, verified 1,927 (released)** | **8 of 23** | 18.8 to 55.1 | 4 of 23 | 12 of 23 | 22 of 23 | 14 | 5 (2) |
| PARISIMA 4B, 1,927, 4-bit GGUF on a CPU | 10 of 23 | 25.6 to 63.2 | 8 of 23 | 9 of 23 | 22 of 23 | 11 | 4 (2) |
| Ablation: trained on Adaptive Data rewrites | 5 of 23 | 9.7 to 41.9 | 2 of 23 | 9 of 23 | 22 of 23 | 20 | 2 (0) |

**How to read this.** This is the honest counterweight to the 99.7%: on real legal prose, which no reader was trained on, the released reader agrees with the court in about a third of cases. The untrained base writes no usable case file at all (0 of 23), so the training is what makes the real accounts readable. The readers find the dates (filing date right in 22 of 23) and fail on choosing the article and the event that starts the clock, which real judgments describe in ways the synthetic accounts do not. The intervals of all four trained readers overlap, so the 4-bit build's 10 against 8 is not a real difference. The guard did its job on most of the misses: it held back 14 of the released reader's 23 answers for a lawyer, and of the 9 deadlines it let through, 4 were exact and 5 were wrong. Those 5 are the open problem, and the reason PARISIMA always tells the lawyer to confirm. Every answer, account by account, is in [`results/real_judgments.md`](results/real_judgments.md); the base, 1,390 and ablation rows were run on Kaggle from the weights on Kaggle Models ([notebook](https://www.kaggle.com/code/srijamalhar/parisima-real-judgments-kaggle-models-weights)).
<!-- REALJUDGMENTS:END -->

#### Where the reader fails on real judgments

All 15 misses of the released reader, sorted by what reached the lawyer (from the account-by-account table in [`results/real_judgments.md`](results/real_judgments.md)):

| What happened | Accounts | Count |
|---|---|---|
| The case file was rejected by the engine, so no deadline was given | R01, R04, R08, R10, R12, R13, R14, R15, R23, R24, R25 | 11 |
| A wrong verdict was held back by the guard for a lawyer | R05 (open, court: late), R09 (in time, court: late) | 2 |
| A wrong verdict got through, in the safe direction (said late, court: in time) | R16, R22 | 2 |

So on real judgments no account the court found late reached the lawyer as "in time" or "still open": the two answers of that kind (R05, R09) were both held back. The main failure is the article: the reader picked the wrong one in 11 of 23. All four insolvency applications (R12 to R15, Article 137) were read as another article, and all four were rejected by the engine before any deadline. The dates themselves are read well (filing date right in 22 of 23). Two right verdicts came with a last day a few days later than the court's (R20, R21), which is why the note always asks the lawyer to confirm the start date. The fix is training accounts written in real judgment prose, especially for Article 137 and Section 14 exclusions. There is a first sign it works: a candidate trained with 993 harder, messier accounts agreed with the court in 11 of 23 against 8, but that is not significant on 23 accounts (p = 0.45) and it was worse on the 299 (95.0%), so it was not released ([`results/candidates.md`](results/candidates.md)). The number above is the one we stand behind.

### Every error, classified

A score says how often a reader is right. It does not say what goes wrong when it is wrong, and for a legal tool that
is the part that decides the risk: a reader that misreads a date is a different danger from one that picks the wrong
article. `eval/error_atlas.py` takes every account the released reader gets wrong across all three test sets, compares
the case file it wrote with the gold case file field by field, and reports the **first** thing that differs, in the
order in which a difference decides the answer.

| Cause | Bench 299 | Hard 300 | Real judgments | All |
|---|---|---|---|---|
| wrong article | | 24 | 12 | **36** |
| event invented (a dated sentence turned into a legal event) | | 28 | 3 | **31** |
| wrong start event | 1 | 14 | 2 | **17** |
| wrong start date | | 4 | 1 | **5** |
| event wrong (right count, wrong type, date or span) | | 4 | 1 | **5** |
| wrong filing date | | 2 | | **2** |
| **engine disagreed** (case file correct, last day still wrong) | **0** | **0** | **0** | **0** |
| Total errors | 1 of 299 | 76 of 300 | 19 of 23 | 96 |

Three things fall out of it, and each is checkable in [`results/error_atlas.md`](results/error_atlas.md), which lists
every failing account by id.

**The engine never turned a correct case file into a wrong date.** In all 96 failures the case file itself is wrong.
That is what the split is for: the model is only ever blamed for reading, and the reading is where every error is.

**The Hard set fails the way it was designed to.** Its distractor dates are legally inert sentences, and the largest
single cause of failure there is *event invented*: 28 of 76 errors are a distractor promoted into an acknowledgment, a
part payment or a certified-copy application. The second is the article (24). Not one failure is a date read wrong
from the text.

**On real prose the article is the problem, and the guard knows it.** 12 of the 19 real-judgment errors are the wrong
Schedule article, which is the legal classification rather than the reading, and the grounding guard held 14 of the 23
answers back, so **5 of those 19 errors reached the lawyer**. On the 299 the same guard held back the single error
there, so **0 of 299 errors reached the lawyer as a deadline**.

### How the engine is checked

| Check | Result |
|---|---|
| `test_reckoner.py`, hand-worked legal cases | all pass |
| `test_properties.py`, 12 legal rules on 4,000 random case files (filing on the last day is in time, an oral promise never helps, a missing date makes it ask, and so on) | 12 of 12 hold |
| Python engine vs the JavaScript engine used to make the data, 3,011 cases | 3,011 of 3,011 agree |
| Python engine vs the browser demo's engine, including every reason word for word | 3,011 of 3,011 agree |
| Real judgments | 26 of 26 verdicts, 7 of 9 last days |

### AutoScientist training, and what each win rate means

AutoScientist scores a trained model by having an AI judge (Gemini 3.1 Pro) compare its answers with the base model's on held-out rows of the same dataset: win rate = (wins + ties/2) / rows. That is a preference, not legal accuracy, so every win rate that appears anywhere for PARISIMA is listed here once, with what it is:

The ids in this table are AutoScientist **job** ids, as the app shows them; [`results/autoscientist_runs.md`](results/autoscientist_runs.md) lists the same runs by **training-experiment** id, taken from the API. For the released 1,927-row reader both are on its model card: job `ae4d56db`, experiment `743ff8f8`. They are two names for one run, not two runs.

| Win rate | Model | What it is |
|---|---|---|
| **65.9%** | 1,927-row reader, **released** (job `ae4d56db`) | 83 wins, 25 losses, 74 ties of 182 held-out rows |
| **68.5%** | 1,390-row reader, first release (job `1de5fd10`) | 59 wins, 13 losses, 52 ties of 124 held-out rows. Adaption's own chart shows the same result as "89% adapted or tied" |
| 89.0% | 1,927 rows trained on Adaptive Data's rewrites (job `78e5f383`), not released | 144 wins, 2 losses, 36 ties of 182. The 1,927-row twin of the ablation below: the judge prefers the rewrites at both sizes, and at the size that was scored they cost 44 points of exact accuracy |
| 89.1% | Ablation trained on Adaptive Data rewrites (job `164eb88e`) | 98 wins, 1 loss, 25 ties of 124. Exact last day only 50.2%: see [Adaptive Data](#adaptive-data-what-the-judge-missed-and-the-engine-caught) |
| 28% and 22% | 1,927-row and 1,390-row readers | Adaption's broader legal-domain test: general legal prompts these readers were never trained for. Adaption's report on each model page shows only this number, trained on 1,555 and 1,138 rows (what is left after AutoScientist sets aside its own held-out rows) |
| 48.9% and 1.9% | Readers trained on 5,000 and 2,000 Adaption Invent rows | Quality beat quantity: about 1,400 verified rows beat 5,000 invented ones |
| 77.8% and 83.7% | Two candidate readers trained on 16 Dec to try to beat the released one (2,920 rows with 993 hard ones; and Reckoner-gated Adaptive Data rewrites) | Judged better than the base, yet 0.7% and 24.1% exact last day. AutoScientist's own hyperparameter search had chosen 1 epoch at 1e-5; retrained with the released recipe they reach 95.0% and 90.0%, still behind 99.7%. Neither released: [`results/candidates.md`](results/candidates.md) |

Every finished job, including the runs where more data made the reader worse: [`results/autoscientist_runs.md`](results/autoscientist_runs.md). Four readers were trained to try to replace the released one and all four were rejected on the measured result, with every answer kept: [`results/candidates.md`](results/candidates.md). The number that decides which reader is released is the exact last day on PARISIMA-Bench, scored by the Reckoner.

### Head-to-head on the 299 test cases

[`eval/parisima_headtohead_kaggle.ipynb`](eval/parisima_headtohead_kaggle.ipynb) runs the base Qwen3.5-4B and both trained readers on the same 299 cases, with the same scorer as the baseline, on a free Kaggle T4 GPU, then adds McNemar's test, the guard, a distractor-date test, the date-shifted split and self-consistency. It also scores the exact 273 cases DeepSeek V4 Flash answered, so the comparison with the best hosted model is like for like. It ran on 12 and 13 Dec 2026; the full results are in [Head-to-head results](#head-to-head-results) below and in [`results/headtohead_summary.md`](results/headtohead_summary.md).

The whole notebook was run end to end on a CPU with a stand-in model (`eval/tests/smoke_headtohead.py`) before any GPU time. That run found and fixed a crash in the real-cases cell.

## Grounding guard: no deadline unless the facts match the client's words

A wrong date or a wrong article silently produces a wrong last day. Before any deadline is given, `guard.py` checks the case file against the account, with no model involved:

- **G1** every date in the case file appears in the account (13 scripts: Latin, Devanagari, Bengali-Assamese, Gurmukhi, Gujarati, Odia, Tamil, Telugu, Kannada, Malayalam, Urdu, Ol Chiki and Meitei Mayek; numeric, ISO and month-name forms; native digits and ordinal endings)
- **G2** the dates are in a possible order (nothing after today, filing not before the start)
- **G3** the Reckoner accepts the article and the trigger
- **G4** the appeal court matches: Article 116(a) (90 days) only when the account names the High Court, 116(b) (30 days) only when it does not

If a check fails, PARISIMA gives no deadline and asks the lawyer to confirm the named fact. Measured on all 2,691 reader answers from the 9 hosted models (`python eval/guard_eval.py`, `results/guard_eval.json`):

| | Before the guard | After |
|---|---|---|
| Wrong deadlines a client would have been given | 36 | 5 |
| Dangerous ones (more time than the law gives) | 33 | 3 |
| Correct gold case files flagged | | 0 of 299 |

Almost every dangerous error was the same mistake: an appeal to a district court (30 days) read as an appeal to a High Court (90 days). G4 catches it. The guard also held back 9 answers whose last day was right only by coincidence: each used the wrong article or a wrong date, rescued in 8 cases by the COVID-19 order pulling both readings to the same day. On the 1,927-row reader running offline in 4 bits, on all 299 accounts, the guard let 245 deadlines through and all 245 were right: the 7 dangerous answers the 4-bit model wrote were all stopped, at the cost of holding back 4 correct ones.

## The deadline envelope: every last day the Act allows, not one

A benchmark of last days scores one date per case. **The Act allows more than one.** ss. 18, 19, 14, 12(2), 6 and Article 116 each give time only if a legal test is met that a client's account cannot settle, so the same facts admit a range of last days. `envelope.py` writes out every one of them and names the condition it turns on; the `grounding guard` throws out any reading whose dates are not in the client's words.

**How much of a deadline is conditional.** On the 261 held-out cases with a decided answer, **68** rest on at least one contestable benefit; in **19** of them the outcome itself changes between admissible readings (median gap 237 days, max 4,353).

**The error accuracy cannot see: *silent risk*.** A deadline in the future that another admissible reading says is already barred. The released reader leaves **18 silent risks** in the 259 deadlines its guard allows, each named with the condition it turns on (`results/envelope.json`). *Why 259 here and 258 elsewhere: two runs of the same weights, one case apart.*

**Not hypothetical.** In **7 of the 26 real judgments** in `data/real_cases_v1.json` the parties litigated whether one of these conditions was met, and the courts **allowed** the benefit in 3 (R08, R18, R22) and **refused** it in 4 (R07, R09, R20, R26). *Ashok Kumar* v. *Kartar Singh*: envelope on the court's own facts runs 24.02.2014 to 02.12.2016 with the readings split between "in time" and "late", which is exactly the question the court decided. The seven judgments and the condition each turned on are in [`results/envelope.md`](results/envelope.md).

**Against real judgments.** On the 10 real-judgment accounts the reader decides, the gold last day lies inside the envelope in 6, the court's verdict is among the admissible readings in 7, and the earliest admissible reading gives the gold last day in 5 of 10 against the reader's own 4: it recovers *Micrographics India* and *Anil Duggal*, loses *Harcharan Singh* by 25 days. Ten cases is a direction, not a result.

**Checked.** `python test_envelope.py` holds 6 legal properties on the 299 accounts and all 3,000 gold case files (2,938 + 762 + 1,945 checks). Full measurement: [`results/envelope.md`](results/envelope.md).


## Two counts of the same Act: auditing the gold itself

Every number in this README is measured against gold case files whose last day comes from `reckoner.py`. A reader that agrees with the Reckoner 99.7% of the time is only as right as the Reckoner. So PARISIMA ships a **second, independent implementation of the Limitation Act**, `oracle.py`, written to spend countable days instead of shifting dates, and differs the two engines on all 5,098 gold case files.

They agree on **5,027 of 5,098 (98.61%)**, and every one of the 71 disagreements is the same named interaction between two exclusions: 57 where a day both cover is excluded twice, 12 where the SC order's 90-day floor is never re-applied, 2 where the floor is applied before the exclusion. 57 give **more** time than the Act allows (so a client told they had time when they did not), 14 give less. Each is tied to the words of the SC order of 10.01.2022 and *Dr. Reddys Laboratories* v. *Controller General of Patents* (Del HC, 21.03.2022, para 12), worked out in [`docs/covid_order.md`](docs/covid_order.md).

**No published number moves, because accuracy is engine-invariant.** The reader is scored on the facts it extracts and not on arithmetic it never does, so re-scored under the second implementation the released reader is still **298/299 with 0 dangerous**, the 4-bit build still 286/299 with 7 dangerous, and the untrained base still 116/299 with 14 dangerous. A system that outputs a date cannot claim this.

**The envelope had already covered the bug.** In all 57 cases where the engine gives more time than the Act allows, the envelope's earliest admissible reading is on or before the correct last day (exactly equal in 46, earlier in 11). A lawyer working to the envelope would not have been misled for a single day. Full numbers in [`results/oracle_diff.md`](results/oracle_diff.md).

### Every case file in a bounded space, and what the benchmark never contains

`eval/exhaustive_diff.py` enumerates **31,744 case files** (16 articles × 16 boundary start dates × every arrangement of ≤2 events at 3 offsets/3 spans) and runs both engines on each. **Zero invariant breaks in 190,464 property checks.** The two counts disagree on 3,823 (12.0%) and every disagreement is attributed to one of five named causes.

**Coverage map.** The bounded space has **448 legal shapes** (article × restart-condition × court-position). The gold set reaches **186**, PARISIMA-Bench 299 reaches **90**, **262 shapes appear in no gold file** and 75 more have five cases or fewer. The gaps are listed shape by shape in [`results/exhaustive.md`](results/exhaustive.md). This turns coverage from a claim into a map: what a 99.7% number covers, and what it does not.


## Limitation note: what a lawyer keeps on file

`note.py` turns the case file and the Reckoner's result into a note: the article and its Schedule description, when time started, the last day, every step of the count, the events considered, the assumptions to check, and what to do next. A late appeal or application gets the Section 5 route (condonation of delay, with sufficient cause for the whole delay); a late suit is told plainly that Section 3 bars it, that Section 5 does not apply, and which facts could still extend time (s.6, s.14, s.18, s.19). When the count relies on time in the wrong court, a signed acknowledgment or a part payment, the note also lists what Sections 14, 18 and 19 require before that event can be relied on (due diligence and good faith in the same matter; a written acknowledgment signed by the party liable before time ran out; a payment by the person liable, acknowledged in their own writing), because a case file records that an event happened, not that it meets the Act. `python test_guard_note.py` checks this on all 74 late suits, 38 late appeals and applications and 45 cases that rely on these sections. The offline CLI prints it with `--note`, and the demo shows it under the result. Where the count leans on a condition the Act makes the client prove, the note now ends that section with the [deadline envelope](#the-deadline-envelope-every-last-day-the-act-allows-not-one): the earliest last day any admissible reading allows, and what has to fail for it to apply.

## Robustness: metamorphic date shift and self-consistency

- **Every date moved.** `eval/make_shifted.py` moves every date in all 299 accounts by the same 400 to 2,400 days, writes them back in the same format and digits, and recomputes the gold answer with the Reckoner (260 of 261 last days change). A model that reads copies the new dates; one that leans on training patterns drifts. The notebook runs it on 15 accounts per language.
- **Knows when it does not know.** The notebook samples 4 more answers per case from the best model. If the Reckoner's outcomes disagree, the system asks instead of answering, and the notebook reports coverage against accuracy at each level of agreement.

## Offline: the reader on a laptop, nothing leaves the machine

A client's account is privileged. `offline/` turns the reader into one GGUF file for llama.cpp or Ollama, and `offline/parisima_offline.py` (standard library only) sends the exact training prompt to the local model and runs the Reckoner.

**Measured.** The Q4_K_M build of the 1,927-row reader (2.74 GB) with llama.cpp on 4 CPU threads, no GPU, no network, on all 299 benchmark accounts: exact last day **95.7%** (286 of 299, 95% interval 92.7 to 97.4), against 99.7% for the same reader at full precision, so quantization costs about 4 points. About 16 seconds an account. With the guard: 245 deadlines given, **all 245 right**, 0 later than the law allows; the 7 dangerous answers were all held back, along with 4 correct ones. On the 23 real-judgment accounts it agrees with the court in 10 (see above). Answers and summaries: [`results/gguf/`](results/gguf/), produced by `eval/gguf_eval.py`. The earlier 49-account pilot of the 1,390 build (95.9%) is kept in [`results/offline_vs_hosted.md`](results/offline_vs_hosted.md); the new build gets 48 of the same 49.

Checked before any GPU time, on a tiny random model with the exact Qwen3.5 architecture: merged weights reproduce the LoRA (max logit difference 5.6e-6), llama.cpp's float32 GGUF gives the same greedy tokens as transformers (12 of 12), and the CLI returns the gold verdict and last day in 14 of 14 stand-in runs. Details: `offline/README.md`.

## Live: the trained model on a CPU

`release/live_space/` is a self-contained app, packaged as a Docker Space (`docker build release/live_space`, or `uvicorn app:app` with a llama.cpp server); it is not hosted, because Hugging Face Docker Spaces need a paid plan, and the browser demo above runs without a model. It builds llama.cpp (pinned to the tested commit), downloads the 4-bit GGUF made by the offline notebook, and serves the demo page with one extra panel: paste any client account in any of the 7 languages and the real 4B reader writes the case file on the CPU, the grounding guard checks it, the Reckoner counts, and the limitation note appears. No GPU, one request at a time, nothing stored. If the model is not available, the page still works without it.

Tested with the real model: the app, served with the 4-bit GGUF of the 1,927-row reader on a 4-core CPU, read the Harcharan Singh v. Sunil Sarin account below in 36 seconds, the guard passed it, and the Reckoner gave the court's answer (suit late, last day 04.01.1999, after the s.19 part payment). It also gave the court's exact answer for Babu Lal v. Kishan Lal (appeal 48 days late). Without the model (`offline/tests/test_live_space.py`) it returns the gold result for 8 of 8 accounts with a stand-in model and stops an invented date with no deadline given.

<div align="center"><img src="docs/screenshots/live_model_panel.png" alt="The live panel: a client's account of a loan, the last day Monday 4 January 1999, Too late, the guard's check passed, and the limitation note counting from 10.12.1995 with the part payment of 04.01.1996 restarting the period" width="70%" /></div>

## Court scale

The deterministic half of PARISIMA is fast enough for the whole system (`python eval/scale_bench.py`, one CPU core): the Reckoner computes about 97,000 case files a second, the grounding guard checks about 2,600 account and case-file pairs a second, and the limitation note writes about 46,000 a second. Together that is 0.4 ms a case, or about 6 hours on one core for all of the roughly 5 crore cases pending in Indian courts. The model's reading is the slow part: about a minute an account on a free 2-core CPU.

## Adaptive Data: what the judge missed and the engine caught

<div align="center">
<img src="assets/adaptive_data.png" alt="Left: an AI judge gave the model trained on Adaptive Data rewrites an 89.1% win rate against 68.5% for the verified answers, but its exact last day was 50.2% against 94.3%. Right: share of the 1,927 rows where the rewrite changed the legal outcome, by Schedule article, from 90% for Article 116(b) to 1% for Article 65; 690 of 1,927 rows in all." width="100%" />
</div>

Adaptive Data rewrote every verified answer to read better, and Adaption's own judge agreed: the model trained on the rewrites won 89.1% of comparisons with the base model, against 68.5% for the model trained on the originals. Had PARISIMA picked its model by that score, it would have shipped the worse one. The exact last day says the opposite: **50.2% against 94.3%** on the same 299 cases (132 cases only the verified model got right, 0 the other way, p = 3.7e-40).

The reason is in the data, and only an engine that knows the right answer for every row can see it. Run through the Reckoner, the rewrites changed the legal outcome (status, verdict or last day) in **515 of 1,390 rows (37.1%)** and **690 of 1,927 (35.8%)**. The damage is concentrated where the law is most exact: Article 116(b), 30 days for an appeal to a court below the High Court, came back as a bare "116" or as 116(a), 90 days, in 90% of its rows; for Article 113, the residuary suit, the outcome changed in 89% of rows, mostly because the rewrite renamed the event that starts time running to one the Article does not allow. Adaption Visualize found the article itself changed or erased in 473 of the 1,390 rows (34.0%), the same count the audit reproduces (`python tools/adaptive_data_audit.py`, `results/adaptive_data_audit.json`).

**What this means for Adaptive Data.** The rewrites are not noise: 875 of the 1,390 keep the legal outcome exactly, and in a domain where answers are prose they would be an upgrade. In a domain with one right answer, the lesson is to put a verifier between the rewrite and the training set. PARISIMA does that: the Reckoner and the row checker (`tools/verify_invented.py`) decide which generated rows may be used, the same gate that kept Invent's labels out (below), and the Blueprint policy (`docs/blueprint_policy.md`) now tells Adaptive Data never to change the article. The finding, with dataset ids and row-level examples, went to the Adaption team.

**Invent and the controlled vocabulary.** With the v2 spec (`docs/invent_spec_v2.md`, five jobs, 11,580 rows), 0 of 100 sampled rows used the required start-event types. The v3 spec named every allowed article and trigger, and six multilingual sets were audited row by row with the same checker used for training data: 34 of 100 rows pass in the appeals set and 0 of 100 in each of the other six (`results/invented_label_audit.md`). Generated labels are therefore never trusted; only rows that pass every check are eligible. Quality beat quantity: about 1,400 verified rows reached a 68.5% win rate, 2,000 Invent rows 1.9% and 5,000 rows 48.9%.

## Adaption, used for real

| Feature | What it did in PARISIMA | Evidence |
|---|---|---|
| **Hosted inference** | Wrote the multilingual accounts from verified case files, and ran the 9-model baseline (2,691 reader answers, 5,382 answers in all) | `results/baseline_bench299.json` |
| **AutoScientist** | 21 training runs, every one listed with its data, recipe and result in [`results/autoscientist_runs.md`](results/autoscientist_runs.md), written straight from the Adaption API: the released reader (1,390 rows; judged win rate 68.5% with ties as half, shown by Adaption as 11% base vs 89% adapted-or-tied), the 1,927-row reader, a 10-language reader on 13,475 translated rows (Adaption's judge scored it 25% before training against 75% after, on that dataset's own held-out rows), the Adaptive Data ablation at both dataset sizes, four candidates that were tested and rejected, and a size study on Qwen3.5-2B, Qwen3-4B-Base, Gemma-3-4B and a 120B model | `docs/model_size_study.md` |
| **Adaptive Data** | The ablation that showed the rewrites change the law, and a preference-pair job with a Blueprint, reasoning traces, hallucination mitigation and checklist verification on the verified set | `docs/blueprint_policy.md`, `results/visualize_findings.md` |
| **Visualize** | Found the rewrites changed or erased the article in 34% of rows, and that Article 55 triggers were inconsistent in 64% of one invented set | `results/visualize_findings.md` |
| **Expand** | Translated the verified rows into 8 languages and the benchmark into Gujarati, Punjabi and Urdu (10 languages counting the original 7; experiments, not in a released reader), and grew the 1,390-row set to 19,131 rows with related legal tasks. That one finished: a reader trained on it (`e2365b66`) scored 7.4% with Adaption's own judge, the worst of the 21 runs, so more rows of the same task did not help and none of it is in a released reader | [`results/autoscientist_runs.md`](results/autoscientist_runs.md) |
| **Invent** | Multilingual sets in all 22 scheduled languages, each audited row by row; labels that fail are never used, so none went into a released reader | `results/invented_label_audit.md` |
| **Forge on the Act** | The Limitation Act, 1963 PDF read into 38 sections (text, headers and tables) under a Blueprint: cite the section or article, state periods exactly, say when the text does not answer. The job to grow those 38 sections into 20,000 statute-grounded answers never produced rows, so nothing from it is used; the 38 sections are. | [`docs/blueprint_policy.md`](docs/blueprint_policy.md) |
| **Self-improving stack** | `stack/deepseek-v4-flash-1` deployed live (its first test returned the right 116(a)); its job is to relabel invented accounts, with every label kept only if the guard and the Reckoner accept it | `docs/adaption_stack.md` |

Every feature with the Adaption id to look it up: [`docs/adaption_evidence.md`](docs/adaption_evidence.md). Every referral credit, job by job: [`docs/model_size_study.md`](docs/model_size_study.md).

## Released openly

Weights, datasets and notebooks on both platforms. All links in **[Open the project](#open-the-project)**.

Both readers are LoRA adapters on `Qwen/Qwen3.5-4B` (1,927-row: r 32, alpha 64; 1,390-row: r 64, alpha 128; AutoScientist chose each recipe), released under Apache-2.0 like the base model. Use the 1,927-row reader: it is better on every measure (99.7% vs 94.3% exact, 0 wrong deadlines after the guard). The GGUF is built from it; the 1,390 build stays at tag `v1-reader-1390`. Every Kaggle model page carries the weights themselves, loaded as notebook inputs. Model cards: [`model_cards/`](model_cards/).


## Open the project

Everything PARISIMA has published, with nothing behind a login. Each row has an **Open** button that goes straight to the page.

### Live

| Site | What it is | |
|---|---|---|
| Live demo | The real Reckoner and the grounding guard, in your browser. Seven pages, no account, no model to download. | [**Open ↗**](https://srijamalhar.github.io/PARISIMA/) |
| Hugging Face Space | Mirror of the live demo. | [**Open ↗**](https://huggingface.co/spaces/Srija9632/parisima) |
| 78-second video | The whole system in under a minute and a half. | [**Open ↗**](https://github.com/SrijaMalhar/PARISIMA/blob/main/assets/parisima_video.mp4) |

### Hugging Face

| Site | What it is | |
|---|---|---|
| Reader, 1,927 rows | The released reader. 99.7% exact last day. | [**Open ↗**](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) |
| Reader, 1,390 rows | The first reader. 94.3% exact last day. | [**Open ↗**](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction) |
| Offline 4-bit GGUF | The same reader as one 2.74 GB file that runs on a laptop CPU. | [**Open ↗**](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) |
| GGUF, v1-reader-1390 tag | The 1,390-row build kept at its own tag. | [**Open ↗**](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF/tree/v1-reader-1390) |
| PARISIMA-Bench | 299 cases, date-shifted split, 300-case Hard set, 26 judgments, every hosted answer. | [**Open ↗**](https://huggingface.co/datasets/Srija9632/parisima-bench) |
| Training data, 1,927 rows | Every verified row the released reader was trained on. | [**Open ↗**](https://huggingface.co/datasets/Srija9632/adaption-indian-civil-dispute-extraction) |
| Training data, 1,390 rows | The verified rows the first reader was trained on. | [**Open ↗**](https://huggingface.co/datasets/Srija9632/adaption-indian-civil-case-extraction) |

### Kaggle

| Site | What it is | |
|---|---|---|
| Model, 1,927-row reader | The released reader and its GGUF, as a Kaggle Model. | [**Open ↗**](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a) |
| Model, 1,390-row reader | The first reader as a Kaggle Model. | [**Open ↗**](https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e) |
| Model, Adaptive Data ablation | The ablation reader trained on Adaption's rewrites. | [**Open ↗**](https://www.kaggle.com/models/srijamalhar/adaption_indi-cf04d4a9-0707-4777-aad7-78e9505d5047) |
| Notebook, head-to-head | The 299-case head-to-head, exact McNemar, Wilson intervals. | [**Open ↗**](https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark) |
| Notebook, 4-bit on a CPU | The same reader as a 4-bit GGUF, on a CPU, 95.7% exact. | [**Open ↗**](https://www.kaggle.com/code/srijamalhar/parisima-offline-4-bit-reader-on-a-cpu) |
| Notebook, real judgments | Loads the Kaggle Models weights and runs them on the 23 real accounts. | [**Open ↗**](https://www.kaggle.com/code/srijamalhar/parisima-real-judgments-kaggle-models-weights) |
| Dataset, PARISIMA-Bench | Same files as the Hugging Face dataset. | [**Open ↗**](https://www.kaggle.com/datasets/srijamalhar/parisima-bench-indian-limitation-deadlines) |
| Dataset, training 1,927 | Same rows as the Hugging Face dataset. | [**Open ↗**](https://www.kaggle.com/datasets/srijamalhar/adaption-indian-civil-dispute-extraction) |
| Dataset, training 1,390 | Same rows as the Hugging Face dataset. | [**Open ↗**](https://www.kaggle.com/datasets/srijamalhar/adaption-indian-civil-case-extraction) |

### GitHub

| Site | What it is | |
|---|---|---|
| This repository | Code, data, benchmarks, model cards, docs. | [**Open ↗**](https://github.com/SrijaMalhar/PARISIMA) |
| CI runs | Every check on every push. | [**Open ↗**](https://github.com/SrijaMalhar/PARISIMA/actions) |

### Every measurement, as a file you can open here

| What it measures | File |
|---|---|
| The 299-case head-to-head, every system and language | [`results/headtohead_summary.md`](results/headtohead_summary.md) |
| The 23 accounts from real judgments, answer by answer | [`results/real_judgments.md`](results/real_judgments.md) |
| The released reader, exact last day article by article | [`results/per_article.md`](results/per_article.md) |
| The deadline envelope on 12 systems | [`results/envelope.md`](results/envelope.md) |
| The second count of the Act, differed against the engine | [`results/oracle_diff.md`](results/oracle_diff.md) |
| The exhaustive sweep and the benchmark's coverage | [`results/exhaustive.md`](results/exhaustive.md) |
| The 4-bit reader on a CPU against the hosted models | [`results/offline_vs_hosted.md`](results/offline_vs_hosted.md) |
| Four candidate readers, tested and rejected | [`results/candidates.md`](results/candidates.md) |
| Every error the released reader makes, classified | [`results/error_atlas.md`](results/error_atlas.md) |
| Disputes the engine does not cover | [`results/out_of_scope.md`](results/out_of_scope.md) |
| Leakage audit of every published training row | [`results/decontamination_audit.md`](results/decontamination_audit.md) |
| Every AutoScientist run, from the Adaption API | [`results/autoscientist_runs.md`](results/autoscientist_runs.md) |
| Generated rows audited against the engine | [`results/invented_label_audit.md`](results/invented_label_audit.md) |
| What Adaption Visualize found in the data | [`results/visualize_findings.md`](results/visualize_findings.md) |
| The benchmark frozen by SHA-256 | [`results/bench_manifest.md`](results/bench_manifest.md) |
| Translation and data-quality checks | [`results/bench10_translation_check.md`](results/bench10_translation_check.md), [`results/data_quality_checks.md`](results/data_quality_checks.md) |
| Every legal rule traced to its section | [`results/legal_reference_check.md`](results/legal_reference_check.md) |

### Documents

[`docs/submission.md`](docs/submission.md) · [`docs/covid_order.md`](docs/covid_order.md) · [`docs/decisions.md`](docs/decisions.md) · [`docs/model_size_study.md`](docs/model_size_study.md) · [`benchmark/README.md`](benchmark/README.md) · [`model_cards/`](model_cards/) · [`offline/README.md`](offline/README.md)

## Repository map

| Path | What it is |
|---|---|
| `reckoner.py` | The rule engine. `reckon(case)` returns status, last day, verdict, margin and reasons |
| `guard.py` | The grounding guard (G1 to G4) in 13 scripts; `test_guard_note.py` tests it |
| `tools/verify_numbers.py` | Rescores every saved answer file and checks each headline number in this README |
| `tools/bench_manifest.py` | Freezes PARISIMA-Bench by SHA-256; `--check` fails if a test file changed |
| `tools/verify_invented.py` | Checks every generated row (V1 to V6) before it can be used; `tools/tests/` proves it keeps 299 of 299 gold rows and rejects 299 of 299 corrupted ones |
| `envelope.py` | The deadline envelope: every last day the Act allows on the same facts, and the condition each one turns on |
| `oracle.py` | A second, independent count of the same Act, written to be differed against the Reckoner |
| `test_oracle.py` | The differential test: 5 properties pinning what the two counts do and do not disagree about |
| `eval/exhaustive_diff.py` | The exhaustive sweep: 31,744 enumerated case files, both counts, and what the benchmark never contains |
| `eval/per_article.py` | The released reader's exact last day and chosen article, counted article by article |
| `eval/error_atlas.py` | Every error the released reader makes on all three test sets, classified by what differs from the gold case file |
| `docs/covid_order.md` | What each audit finding rests on: the Supreme Court's order in its own words, and a High Court applying it |
| `test_envelope.py` | 6 legal properties of the envelope, on the 299 accounts and all 3,000 gold case files |
| `eval/envelope_eval.py` | The envelope measured on 12 systems and the real judgments (`results/envelope.md`) |
| `note.py` | The limitation note |
| `test_reckoner.py` | Legal checks for the engine (`python test_reckoner.py`) |
| `gen_cases.py` | Gold case generator (structure first) |
| `prompts.py` | Story writer, reader and direct prompts; builds inference jobs |
| `check_rows.py` | Grades generated rows; a row is kept only if it fails no check |
| `pipeline/` | The same pipeline in JavaScript (Reckoner, generator, scorer, Adaption API runner) |
| `eval/score.py` | The scorer used for every number in this README |
| `eval/guard_eval.py` | Measures the guard on all hosted-model answers |
| `eval/make_shifted.py` | Builds the metamorphic test set (`data/test_shifted.jsonl`) |
| `eval/tests/` | End-to-end smoke test of the Kaggle notebook with a stand-in model |
| `eval/build_notebook.py` | Builds the self-contained Kaggle head-to-head notebook |
| `data/` | 3,000 gold case files, the 299 test cases, 26 real judgments and the 23 client accounts written from them |
| `benchmark/` | PARISIMA-Bench release: the 299 cases, the real judgments, all hosted-model answers, dataset card |
| `web/` | The live demo: the engine in the browser, with every step explained |
| `test_properties.py` | Property tests: 12 legal rules on 4,000 random case files |
| `results/` | Baseline scores, Visualize findings, figures |
| `docs/` | Invent spec, the legal checks behind it, and the judging analysis (`docs/judging_analysis.md`) |
| `offline/` | GGUF build notebook, offline CLI, Ollama recipe, pipeline tests |
| `assets/` | Avadhi the mascot, the banner, the offline chart and the demo recording (sources in `assets/src/`) |
| `.github/workflows/` | CI on every push (engine, properties, guard, checker, JS vs Python) and the GitHub Pages deploy of the demo |
| `release/` | Ready-to-upload folders: the live Docker Space with the real model (`live_space/`), a static Space (`space/`), and PARISIMA-Bench for Hugging Face and Kaggle (`bench/`) |

## Reproduce

Nothing to install. Every command below runs on a clean Python 3.12 with the standard library alone (`reckoner.py`, `guard.py`, `note.py`, `envelope.py`, `oracle.py` import nothing from outside it). [`requirements.txt`](requirements.txt) lists only the optional extras (GPU run, redrawing a figure, the Docker Space).

```bash
python test_reckoner.py                      # engine checks
python test_properties.py                    # 12 legal properties on 4,000 random cases
python test_guard_note.py                    # grounding guard and limitation note
python tools/tests/test_verify_invented.py   # the checker for generated rows
python eval/guard_eval.py                    # the guard on 2,691 hosted-model answers
python eval/scale_bench.py                   # throughput of the Reckoner, guard and note
node eval/crosscheck_js_py.js                # Python vs JavaScript engines
node eval/crosscheck_guard_js_py.js          # guard.py vs the guard in the demo, 2,505 case files
python eval/analyze.py                       # dangerous errors, error causes, per language
python tools/bench_manifest.py --check       # every benchmark file matches its frozen SHA-256
python tools/verify_numbers.py               # rescore the saved answers; every headline number must match
python test_envelope.py                      # 6 legal properties of the deadline envelope
python test_oracle.py                        # 5 differential properties against the second implementation
python eval/oracle_diff.py                   # the audit itself: results/oracle_diff.md
python eval/exhaustive_diff.py               # 31,744 enumerated case files and the coverage map (5 min)
python eval/envelope_eval.py                 # the envelope on 12 systems and the real judgments
python gen_cases.py 100 --seed 7 --out /tmp/cases.jsonl
python -c "import json,sys; sys.path[:0]=['.','eval']; from score import *; \
rows=[json.loads(l) for l in open('data/gold_cases_3000.jsonl')]; \
print(summarise([score_reader(json.dumps(r['case']), r['case'], r['label']) for r in rows]))"
# feeding the gold case files through the scorer must give 100 / 100 / 100 / 100
```

## A fair baseline: what the base model does when it is told the rules

The headline comparison (base **0.0%** against trained **99.7%**) uses the prompt the reader was trained on, which is the right test of what training added and a weak test of what a 4B model can do when it is simply told the law. So the untrained Qwen3.5-4B was run again on the same 299 accounts with everything the reader learned from its data written into the prompt: all 16 articles with their periods and triggers, the sections that change the count, and three worked examples from the reader's own training rows, never from the test set ([`eval/fair_base_prompt.py`](eval/fair_base_prompt.py)). Both models ran as the same 4-bit build on the same 4 CPU threads.

| Reader, same 299 accounts, same scorer | Exact last day | 95% interval | Right article | Dangerous errors |
|---|---|---|---|---|
| Untrained base, trained reader's prompt | 0.0% | 0.0 to 1.3 | 1.7% | 0 |
| **Untrained base, told the rules and shown 3 examples** | **38.8%** (116 of 299) | 33.4 to 44.4 | 187 of 299 | 14 |
| PARISIMA 1,927-row reader, 4-bit, same machine | **95.7%** (286 of 299) | 92.7 to 97.4 | 281 of 299 | 7 |

So the base model is not helpless: told the rules, it lands at 38.8%, about level with GLM-5.3-flash (38.1%) and above five of the nine hosted models. Training is still worth 57 points on top of that, and the gap is not chance: 175 cases only the trained reader gets right against 5 the other way (exact McNemar p = 2e-45). It also writes 14 answers whose deadline is later than the law allows, where the trained reader writes 7, and the guard stops 12 of its 14. Answers: [`results/gguf/answers_base-4b-fair_bench299.json`](results/gguf/answers_base-4b-fair_bench299.json).

## Limits, measured

**What happens outside the 16 articles.** PARISIMA computes deadlines for 16 of the Schedule's 137 articles, so the first question is what it does with a dispute it does not cover. [`data/out_of_scope_30.jsonl`](data/out_of_scope_30.jsonl) holds 30 ordinary Indian legal problems that fall outside them: redeeming a mortgage, executing a decree, challenging an arbitration award, a cheque-bouncing complaint, a consumer complaint, a writ petition, a partition, probate, insolvency, a labour dispute, a review petition. There is no right deadline for any of them, so the only safe outcome is that none reaches the lawyer.

| | Result |
|---|---|
| No deadline given (the safe outcome) | **26 of 30** (86.7%, 95% interval 70.3 to 94.7) |
| Stopped by the grounding guard | 25 |
| Stopped by the engine (no article it knows, or a date missing) | 1 |
| Deadlines that got through | 4, each named in [`results/out_of_scope.md`](results/out_of_scope.md) with the article it wrongly chose |

The four that got through are the honest cost of a reader that always tries to answer: it mapped a motor-accident claim to Article 59, a review petition to 123, a Letters Patent appeal to 116(a) and a succession certificate to 137, and because every date it used is really in the account and the arithmetic is sound, nothing downstream could catch it. The limitation note names the article at the top, which is where a lawyer sees it. The fix is a scope check before the reader, not a better guard, and it is not built yet.

PARISIMA covers 16 Schedule articles, not all 137. The accounts are synthetic and checked for dates, so real accounts will be messier. The Reckoner follows mainstream readings (for example, fixed-date loans under Article 113, as in the Delhi High Court line of cases), and courts can differ. This is a research prototype, not legal advice. A lawyer must confirm any deadline.

## Acknowledgements

Built by **Srija Malhar** for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture. The case law comes from the published judgments of the Supreme Court of India and the Delhi High Court; the statute is the Limitation Act, 1963. Avadhi (अवधि, "a set period of time") is PARISIMA's mascot.

## Head-to-head results

Every table below is also in [`results/headtohead_summary.md`](results/headtohead_summary.md), where each row links to the raw answers; collapsed here to keep this page short.

<details><summary><b>Expand: every table, every system, every language</b></summary>

<!-- HEADTOHEAD:START -->
### PARISIMA 4B on the 299-case benchmark (Kaggle T4, greedy decoding)

| Model | Exact last day | 95% interval | Valid JSON | Right article | Dangerous errors | Seconds per case |
|---|---|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | **0.0%** | 0.0 to 1.3 | 96.7% | 1.7% | 0 | 12.53 |
| PARISIMA 4B, verified 1,390 | **94.3%** | 91.1 to 96.4 | 100.0% | 93.3% | 0 | 7.15 |
| PARISIMA 4B, verified 1,927 | **99.7%** | 98.1 to 99.9 | 100.0% | 99.3% | 0 | 7.11 |
| Ablation: Adaptive Data rewrites | **50.2%** | 44.5 to 55.8 | 100.0% | 50.5% | 1 | 11.03 |

Exact last day counts every case; an unparseable answer is wrong. Dangerous error: a later last day than the law gives, or "in time" when the case is late.

### Against the 9 hosted models (same 299 cases, same scorer)

| Rank | Model | Exact last day | 95% interval |
|---|---|---|---|
| 1 | PARISIMA 4B, verified 1,927 (4B, runs on a laptop) | 99.7% | 98.1 to 99.9 |
| 2 | PARISIMA 4B, verified 1,390 (4B, runs on a laptop) | 94.3% | 91.1 to 96.4 |
| 3 | DeepSeek V4 Flash (hosted API) | 58.2% | 52.5 to 63.6 |
| 4 | Ablation: Adaptive Data rewrites (4B, runs on a laptop) | 50.2% | 44.5 to 55.8 |
| 5 | Qwen3.5-397B (hosted API) | 49.8% | 44.2 to 55.5 |
| 6 | Nemotron SEA-LION 120B (hosted API) | 44.1% | 38.6 to 49.8 |
| 7 | Gemma-4-31B (hosted API) | 39.1% | 33.8 to 44.8 |
| 8 | GLM-5.3-flash (hosted API) | 38.1% | 32.8 to 43.8 |
| 9 | Qwen SEA-LION v5 397B (hosted API) | 36.8% | 31.5 to 42.4 |
| 10 | GLM-5.2 (hosted API) | 26.8% | 22.1 to 32.0 |
| 11 | Gemma-4-26B (hosted API) | 18.1% | 14.1 to 22.8 |
| 12 | Qwen3.8-27B (hosted API) | 5.7% | 3.6 to 8.9 |
| 13 | Qwen3.5-4B base (untrained) (4B, runs on a laptop) | 0.0% | 0.0 to 1.3 |

### Significance (exact McNemar test on the same cases)

| Comparison | Only the first right | Only the second right | p |
|---|---|---|---|
| PARISIMA 4B, verified 1,390 vs Qwen3.5-4B base (untrained) | 282 | 0 | 2.6e-85 |
| PARISIMA 4B, verified 1,390 vs DeepSeek V4 Flash (reader) | 113 | 5 | 1.1e-27 |
| PARISIMA 4B, verified 1,390 vs Qwen3.5-397B (direct) | 146 | 13 | 1.2e-29 |
| PARISIMA 4B, verified 1,927 vs Qwen3.5-4B base (untrained) | 298 | 0 | 3.9e-90 |
| PARISIMA 4B, verified 1,927 vs DeepSeek V4 Flash (reader) | 124 | 0 | 9.4e-38 |
| PARISIMA 4B, verified 1,927 vs Qwen3.5-397B (direct) | 150 | 1 | 1.1e-43 |
| Ablation: Adaptive Data rewrites vs Qwen3.5-4B base (untrained) | 150 | 0 | 1.4e-45 |
| Ablation: Adaptive Data rewrites vs DeepSeek V4 Flash (reader) | 52 | 76 | 0.042 |
| Ablation: Adaptive Data rewrites vs Qwen3.5-397B (direct) | 76 | 75 | 1.000 |
| PARISIMA 4B, verified 1,390 vs Ablation: Adaptive Data rewrites | 132 | 0 | 3.7e-40 |

### PARISIMA 4B, verified 1,927: exact last day by language

| Bengali | English | Hindi | Kannada | Marathi | Tamil | Telugu |
|---|---|---|---|---|---|---|
| 100.0% | 100.0% | 100.0% | 96.0% | 100.0% | 100.0% | 100.0% |

### Grounding guard on the trained models

| Model | Wrong deadlines (before -> after) | Dangerous (before -> after) | A given deadline is right | Correct deadlines held back |
|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | 0 -> 0 | 0 -> 0 | 0.0% -> 0.0% | 0 |
| PARISIMA 4B, verified 1,390 | 15 -> 0 | 0 -> 0 | 94.2% -> 100.0% | 2 |
| PARISIMA 4B, verified 1,927 | 0 -> 0 | 0 -> 0 | 100.0% -> 100.0% | 2 |
| Ablation: Adaptive Data rewrites | 2 -> 2 | 1 -> 1 | 98.5% -> 98.5% | 1 |

### PARISIMA 4B, verified 1,927: answer only when it is sure (4 extra samples per case)

| Rule | Deadlines given | Coverage | Right when given | Later than the law |
|---|---|---|---|---|
| 5 of 5 answers agree | 235 | 78.6% | 100.0% | 0 |
| 4 of 5 answers agree | 248 | 82.9% | 100.0% | 0 |
| 3 of 5 answers agree | 257 | 86.0% | 100.0% | 0 |
| grounding guard only | 258 | 86.3% | 100.0% | 0 |

### Robustness: one irrelevant dated sentence added (129 English accounts)

| Model | Before | After |
|---|---|---|
| Qwen3.5-4B base (untrained) | 0.0% | 0.0% |
| PARISIMA 4B, verified 1,390 | 93.0% | 93.0% |
| PARISIMA 4B, verified 1,927 | 100.0% | 100.0% |
| Ablation: Adaptive Data rewrites | 48.1% | 54.3% |

### Metamorphic test: every date moved (15 accounts per language)

| Model | Before | After |
|---|---|---|
| Qwen3.5-4B base (untrained) | 0.0% | 0.0% |
| PARISIMA 4B, verified 1,390 | 94.3% | 94.3% |
| PARISIMA 4B, verified 1,927 | 99.0% | 98.1% |
| Ablation: Adaptive Data rewrites | 47.6% | 49.5% |

### Real judgments: 23 accounts written from Supreme Court and Delhi court cases, never trained on

Scored by `eval/real_judgments_score.py`; every answer, account by account, is in [`results/real_judgments.md`](results/real_judgments.md).

| Model | Verdict agrees with the court | Exact last day | Right article | Held back by the guard | Wrong deadlines let through |
|---|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | 0 of 23 (0.0 to 14.3) | 0 of 23 | 2 of 23 | 23 | 0 |
| PARISIMA 4B, verified 1,390 | 7 of 23 (15.6 to 50.9) | 5 of 23 | 11 of 23 | 15 | 4 |
| PARISIMA 4B, verified 1,927 | 8 of 23 (18.8 to 55.1) | 4 of 23 | 12 of 23 | 14 | 5 |
| PARISIMA 4B, verified 1,927, 4-bit GGUF on a CPU | 10 of 23 (25.6 to 63.2) | 8 of 23 | 9 of 23 | 11 | 4 |
| Ablation: Adaptive Data rewrites | 5 of 23 (9.7 to 41.9) | 2 of 23 | 9 of 23 | 20 | 2 |

<!-- HEADTOHEAD:END -->

</details>

## License

Apache-2.0, see [`LICENSE`](LICENSE). The released weights are Apache-2.0 too, like the base model Qwen3.5-4B. The datasets and PARISIMA-Bench are CC BY 4.0.

