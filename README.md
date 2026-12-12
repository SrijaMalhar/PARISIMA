# PARISIMA (परिसीमा)

**A small model that can tell when it is too late to go to court.**

PARISIMA is the Hindi title of the Limitation Act, 1963. Under Section 3 of that Act, a court must dismiss a suit filed after its deadline, even if the other side never raises the point, and for suits there is no power to forgive the delay. So the first question in any Indian civil matter is whether the clock is still running.

The clock is not simple to count. The Schedule has 137 articles. Most give three years, but there are periods from 10 days to 30 years, and the starting point changes with the facts. Signed acknowledgments and part payments restart the clock (sections 18 and 19), time spent in the wrong court is excluded (section 14), and so is the Supreme Court's COVID-19 period (15.03.2020 to 28.02.2022).

PARISIMA takes a client's account of a dispute in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali, and returns the last day to file and whether the case is in time.

Built by Srija Malhar for the **Adaptive Intelligence Challenge** by Adaption, hosted on HackCulture.

![PARISIMA results card](results/figures/results_card.png)

## How it works: the model reads, the engine counts

```
client's account (7 languages)
        │
        ▼
 Qwen3.5-4B reader (LoRA, trained with Adaption AutoScientist)
        │   case-file JSON: proceeding, article, start event, events that
        │   pause or restart the clock, filing date, as-of date, missing facts
        ▼
 Reckoner (reckoner.py, deterministic, no ML)
        │
        ▼
 last day to file + verdict (in_time / late / open / expired / ask)
```

Language models are good at reading messy text and bad at date arithmetic. So the model only extracts facts. The Reckoner, a plain Python rule engine for 16 Schedule articles and sections 3, 4, 6/8, 12, 14, 18 and 19, does every calculation. If a needed date is missing, it answers `ask` and names the missing fact instead of guessing.

The baseline below shows why this split matters. The same hosted model, DeepSeek V4 Flash, got the exact last day right **58.2%** of the time as a reader feeding the Reckoner, against **47.5%** when it computed the deadline itself.

## Data: structure first, story second

Every training and test case is built backwards from a correct answer:

1. `gen_cases.py` samples a case file (article, dates, events) and the Reckoner labels it. The label is correct by construction.
2. A hosted model (Qwen3.5-397B on Adaption) writes the client's account in one of 7 languages from that case file.
3. Every date in the case file must appear in the account character for character, or the row is thrown away. `check_rows.py` grades rows the same way.

`data/gold_cases_3000.jsonl` holds 3,000 gold case files with labels. The fixed test set is 299 of them (`data/test_ids_299.json`). The training sets (1,390 and 1,927 rows) were built from cases outside the test set.

**Leakage check.** I matched 200 training rows (the first 100 of each training set) back to their source cases by story text. All 200 matched, and none was a test case.

## Results

### 9 hosted models on the 299 test cases (12 Dec 2026)

Headline metric: **exact last day**. A right verdict can come from a wrong date, so the date itself is scored. Every percentage is over all 299 cases, and a failed or unparseable answer counts as wrong. Best of two modes per model: *direct* means the model computes the deadline itself, *reader* means it extracts the case file and the Reckoner computes.

| Model | Best mode | Exact last day | Answers returned |
|---|---|---|---|
| DeepSeek V4 Flash | reader | **58.2%** | 273 / 299 |
| Qwen3.5-397B | direct | 49.8% | 254 / 299 |
| Nemotron SEA-LION 120B | direct | 44.1% | 209 / 299 |
| Gemma-4-31B | direct | 39.1% | 299 / 299 |
| GLM-5.3-flash | direct | 38.1% | 153 / 299 |
| Qwen SEA-LION v5 397B | direct | 36.8% | 179 / 299 |
| GLM-5.2 | reader | 26.8% | 186 / 299 |
| Gemma-4-26B | direct | 18.1% | 299 / 299 |
| Qwen3.8-27B | direct | 5.7% | 23 / 299 |

Label mix: 88 in_time, 61 late, 61 open, 51 expired, 38 ask. Always guessing the most common verdict scores 29.4%. Full numbers are in `results/baseline_bench299.json` and the method is in `results/README_baseline.txt`. The baseline cost about $25 of Adaption inference.

### Letting the engine count makes errors safer

`eval/analyze.py` looks past accuracy at the errors that hurt a client. A **dangerous error** gives more time than the law does: a later last day, or "in time" when the case is already late. Same nine models, same 299 cases:

| | Model computes the deadline | Model reads, engine counts |
|---|---|---|
| Dangerous errors, all 9 models | 201 | **33** (−84%) |

Even when a hosted model picked the right article, computing the date itself gave the wrong last day in 14% (Nemotron) to 78% (Gemma-4-26B) of cases; Qwen3.5-397B was wrong in 34% and DeepSeek V4 Flash in 27%. When the model only reads, the main error left is choosing the wrong article, which is what the trained 4B reader is for. Full breakdown, including error causes and per-language accuracy: `results/analysis_hosted.json`.

### Eleven real judgments

`data/real_cases_v1.json` holds 6 Supreme Court and 5 Delhi High Court cases entered with the dates in each judgment. The Reckoner reaches the court's verdict in **11 of 11** and the court's exact last day in **6 of 6** judgments that state one, including a COVID-19 extension to 11.10.2023 (Anupam Gupta v. Hershit Kumar Gupta, Delhi HC, 2026). Eight cases have client accounts written only from the judgments' facts; the Kaggle notebook tests the models on them.

### How the engine is checked

| Check | Result |
|---|---|
| `test_reckoner.py`, hand-worked legal cases | all pass |
| `test_properties.py`, 12 legal rules on 4,000 random case files (filing on the last day is in time, an oral promise never helps, a missing date makes it ask, and so on) | 12 of 12 hold |
| Python engine vs the JavaScript engine used to make the data, 3,011 cases | 3,011 of 3,011 agree |
| Python engine vs the browser demo's engine, including every reason word for word | 3,011 of 3,011 agree |
| Real judgments | 11 of 11 verdicts, 6 of 6 last days |

### AutoScientist training

| Training data | Rows | Best win rate vs base Qwen3.5-4B |
|---|---|---|
| Verified (structure first) | 1,390 | **68.6%** (59 wins, 13 losses, 52 ties of 124) |
| Verified (structure first) | 1,927 | **65.9%** (83 wins, 25 losses, 74 ties of 182) |
| Adaption Invent, same spec | 5,000 | 48.9% |
| Adaption Invent, same spec | 2,000 | 1.9% |

Win rate = (wins + ties/2) / n. Gemini 3.1 Pro judged each model against the base on that dataset's own held-out rows. Because each row of the table has its own held-out split, these numbers show the direction but are not a head-to-head comparison.

### Head-to-head on the 299 test cases

`eval/parisima_headtohead_kaggle.ipynb` runs the base Qwen3.5-4B and both trained models on the same 299 cases, with the same scorer as the baseline, on a free Kaggle T4 GPU. It also scores them on the exact 273 cases DeepSeek V4 Flash answered, so the comparison with the best hosted model is like for like. Results will be added here when the run finishes. If the Adaptive Data ablation is attached as a Kaggle input, the notebook also runs it and tests it against the verified model on the same cases (see below).

The whole notebook was run end to end on a CPU with a stand-in model (`eval/tests/smoke_headtohead.py`) before spending GPU time. That run found and fixed a crash in the real-cases cell.

## Grounding guard: no deadline unless the facts match the client's words

A wrong date or a wrong article silently produces a wrong last day. Before any deadline is given, `guard.py` checks the case file against the account, with no model involved:

- **G1** every date in the case file appears in the account (7 scripts, numeric, ISO and month-name forms, Indic digits)
- **G2** the dates are in a possible order (nothing after today, filing not before the start)
- **G3** the Reckoner accepts the article and the trigger
- **G4** the appeal court matches: Article 116(a) (90 days) only when the account names the High Court, 116(b) (30 days) only when it does not

If a check fails, PARISIMA gives no deadline and asks the lawyer to confirm the named fact. Measured on all 2,691 reader answers from the 9 hosted models (`python eval/guard_eval.py`, `results/guard_eval.json`):

| | Before the guard | After |
|---|---|---|
| Wrong deadlines a client would have been given | 36 | 5 |
| Dangerous ones (more time than the law gives) | 33 | 3 |
| Correct gold case files flagged | | 0 of 299 |

Almost every dangerous error was the same mistake: an appeal to a district court (30 days) read as an appeal to a High Court (90 days). G4 catches it. The guard also held back 9 answers whose last day was right only by coincidence: each used the wrong article or a wrong date, rescued in 8 cases by the COVID-19 order pulling both readings to the same day. Dates were never the hosted models' problem; the check exists for the small 4B reader, and the Kaggle notebook measures it there.

## Limitation note: what a lawyer keeps on file

`note.py` turns the case file and the Reckoner's result into a note: the article and its Schedule description, when time started, the last day, every step of the count, the events considered, the assumptions to check, and what to do next. A late appeal or application gets the Section 5 route (condonation of delay, with sufficient cause for the whole delay); a late suit is told plainly that Section 3 bars it, that Section 5 does not apply, and which facts could still extend time (s.6, s.14, s.18, s.19). `python test_guard_note.py` checks this on all 74 late suits and 38 late appeals and applications in the test set. The offline CLI prints it with `--note`, and the demo shows it under the result.

## Robustness: metamorphic date shift and self-consistency

- **Every date moved.** `eval/make_shifted.py` moves every date in all 299 accounts by the same 400 to 2,400 days, writes them back in the same format and digits, and recomputes the gold answer with the Reckoner (260 of 261 last days change). A model that reads copies the new dates; one that leans on training patterns drifts. The notebook runs it on 15 accounts per language.
- **Knows when it does not know.** The notebook samples 4 more answers per case from the best model. If the Reckoner's outcomes disagree, the system asks instead of answering, and the notebook reports coverage against accuracy at each level of agreement.

## Live: the trained model on a free CPU

`release/live_space/` is a Hugging Face Docker Space. It builds llama.cpp (pinned to the tested commit), downloads the 4-bit GGUF made by the offline notebook, and serves the demo page with one extra panel: paste any client account in any of the 7 languages and the real 4B reader writes the case file on the CPU, the grounding guard checks it, the Reckoner counts, and the limitation note appears. No GPU, one request at a time, nothing stored. If the model is not available, the page still works without it.

Tested without the 4B model (`offline/tests/test_live_space.py`): with a stand-in model the app returns the gold result and a note for 8 of 8 accounts, stops an invented date with no deadline given, talks to a real llama.cpp server correctly, and the panel works in a headless browser. The Docker image itself has not been built here.

## Court scale

The deterministic half of PARISIMA is fast enough for the whole system (`python eval/scale_bench.py`, one CPU core): the Reckoner computes about 97,000 case files a second, the grounding guard checks about 2,600 account and case-file pairs a second, and the limitation note writes about 46,000 a second. Together that is 0.4 ms a case, or about 6 hours on one core for all of the roughly 5 crore cases pending in Indian courts. The model's reading is the slow part: about a minute an account on a free 2-core CPU.

## Offline: the reader on a laptop, nothing leaves the machine

A client's account is privileged. `offline/` turns the reader into one GGUF file for llama.cpp or Ollama, and `offline/parisima_offline.py` (standard library only) sends the exact training prompt to the local model and runs the Reckoner. `offline/parisima_offline_gguf_kaggle.ipynb` merges, converts, quantizes to Q8_0 and Q4_K_M, and measures accuracy and CPU speed of the quantized files against the full-precision model.

Checked before any GPU time, on a tiny random model with the exact Qwen3.5 architecture: merged weights reproduce the LoRA (max logit difference 5.6e-6), llama.cpp's float32 GGUF gives the same greedy tokens as transformers (12 of 12), the whole offline notebook runs end to end, and the CLI returns the gold verdict and last day in 14 of 14 stand-in runs. Details: `offline/README.md`.

## What I found about the platform

- **Adaptive Data changed correct labels.** On the 1,390-row set, Adaption Visualize showed the "enhanced" completions changed or erased the legal article in **473 rows (34.0%)**. 353 got a different article, 114 got null and 6 got blank. 78 rows got "116", which is not a valid answer here: it has to be 116(a), 90 days to a High Court, or 116(b), 30 days to another court. Because the Reckoner knows the right answer for every row, these are measurable errors, not differences of style. I trained on the original completions. Details: `results/visualize_findings.md`.
- **Invent ignored the controlled vocabulary at scale.** Same spec (`docs/invent_spec_v2.md`), five jobs, 11,580 rows in total. In the 5,000-row and 3,000-row sets, 0 of 100 sampled rows used the required start-event types. In the 5,000-row set, 0 of 100 gave the article in the required form.
- **Quality beat quantity.** About 1,400 verified rows reached a 68.6% win rate. 2,000 Invent rows reached 1.9%, and 5,000 reached 48.9%.

I reported both issues to the Adaption team with dataset ids and row-level examples.

## Adaption features used

Invent (5 jobs, 11,580 rows), Adaptive Data (2 datasets), Visualize (label-change analysis), AutoScientist (4 training runs, 2 models published), and hosted inference (the 9-model baseline and the story writer).

## Published models

| Model | Hugging Face | Kaggle |
|---|---|---|
| Reader, 1,390 verified rows | [Srija9632/adaption_indian_civil_case_extraction](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction) | [kaggle.com/models/srijamalhar/…36806449](https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e) |
| Reader, 1,927 verified rows | [Srija9632/adaption_indian_civil_dispute_extract](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) | [kaggle.com/models/srijamalhar/…6edc8fe5](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a) |

Both are LoRA adapters (r 64) on `Qwen/Qwen3.5-4B`, trained on `Qwen3_5ForConditionalGeneration`. Model cards: `model_cards/`.

## Repository map

| Path | What it is |
|---|---|
| `reckoner.py` | The rule engine. `reckon(case)` returns status, last day, verdict, margin and reasons |
| `guard.py` | The grounding guard (G1 to G4); `test_guard_note.py` tests it |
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
| `data/` | 3,000 gold case files, the 299 test cases and 11 real judgments |
| `benchmark/` | PARISIMA-Bench release: the 299 cases, the real judgments, all hosted-model answers, dataset card |
| `web/` | The live demo: the engine in the browser, with every step explained |
| `test_properties.py` | Property tests: 12 legal rules on 4,000 random case files |
| `results/` | Baseline scores, Visualize findings, figures |
| `docs/` | Invent spec, the legal checks behind it, and the judging analysis (`docs/judging_analysis.md`) |
| `offline/` | GGUF build notebook, offline CLI, Ollama recipe, pipeline tests |
| `release/` | Ready-to-upload folders: the live Docker Space with the real model (`live_space/`), a static Space (`space/`), and PARISIMA-Bench for Hugging Face and Kaggle (`bench/`) |

## Reproduce

```bash
python test_reckoner.py                      # engine checks
python test_properties.py                    # 12 legal properties on 4,000 random cases
python test_guard_note.py                    # grounding guard and limitation note
python eval/guard_eval.py                    # the guard on 2,691 hosted-model answers
python eval/scale_bench.py                   # throughput of the Reckoner, guard and note
node eval/crosscheck_js_py.js                # Python vs JavaScript engines
python eval/analyze.py                       # dangerous errors, error causes, per language
python gen_cases.py 100 --seed 7 --out /tmp/cases.jsonl
python -c "import json,sys; sys.path[:0]=['.','eval']; from score import *; \
rows=[json.loads(l) for l in open('data/gold_cases_3000.jsonl')]; \
print(summarise([score_reader(json.dumps(r['case']), r['case'], r['label']) for r in rows]))"
# feeding the gold case files through the scorer must give 100 / 100 / 100 / 100
```

## Limits

PARISIMA covers 16 Schedule articles, not all 137. The accounts are synthetic and checked for dates, so real accounts will be messier. The Reckoner follows mainstream readings (for example, fixed-date loans under Article 113, as in the Delhi High Court line of cases), and courts can differ. This is a research prototype, not legal advice. A lawyer must confirm any deadline.

## License

MIT, see `LICENSE`.
