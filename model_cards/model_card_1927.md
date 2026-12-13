## PARISIMA Limitation Reader (Qwen3.5-4B LoRA, 1,927 verified rows)

**What it does.** A client describes an Indian civil dispute in plain words, in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. This model reads the account and writes a case-file JSON: proceeding, Schedule article, claim, the event that starts time running, events that pause or restart the clock (signed acknowledgments, part payments, a case in the wrong court, certified-copy time, legal disability), filing date, as-of date and missing facts. The PARISIMA Reckoner, a deterministic rule engine for the Limitation Act, 1963, then computes the last day to file and the verdict. The model reads; the engine does the date arithmetic.

**Training data.** 1,927 synthetic cases built structure first. The rule engine generated each case and its label; Qwen3.5-397B (hosted on Adaption) wrote the client's account; every date in every account was checked against the case file. No real people or cases.
We trained on the original verified answers. Adaption's Adaptive Data "enhanced" versions changed or erased the legal article in 34% of rows (Adaption Visualize, 473 of 1,390), so they were not used.

**Training.** Adaption AutoScientist, base Qwen/Qwen3.5-4B, LoRA, instruction tuning, 3 rounds; the best round is published.

**Evaluation.**
- AutoScientist win rate against the base model: **65.9%** (83 wins, 25 losses, 74 ties on 182 held-out rows; ties count as half; judge: Gemini 3.1 Pro).
- Context: on 299 test cases, the best of 9 large hosted models got the exact last day right 58.2% of the time. A head-to-head of this model on the same 299 cases, scored the same way, will be added to this card.

**How to use.** Prompt = the reader instructions + "\n\nClient's account:\n" + the account. Apply the chat template with thinking disabled, decode greedily, then pass the JSON to the Reckoner.

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3.5-4B", torch_dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, "Srija9632/adaption_indian_civil_dispute_extract")
```

**Limits.** Covers 16 Schedule articles and sections 3, 4, 6/8, 12, 14, 18 and 19, plus the Supreme Court's COVID-19 exclusion (15.03.2020 to 28.02.2022). Trained on synthetic accounts, so real ones may be messier. A research prototype, not legal advice: a lawyer must confirm any deadline.

Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.

## Head-to-head results

<!-- HEADTOHEAD:START -->
### PARISIMA 4B on the 299-case benchmark (Kaggle T4, greedy decoding)

| Model | Exact last day | 95% interval | Valid JSON | Right article | Dangerous errors | Seconds per case |
|---|---|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | **0.0%** | 0.0 to 1.3 | 96.7% | 1.7% | 0 | 12.53 |
| PARISIMA 4B, verified 1,390 | **94.3%** | 91.1 to 96.4 | 100.0% | 93.3% | 0 | 7.15 |
| PARISIMA 4B, verified 1,927 | **99.7%** | 98.2 to 100.0 | 100.0% | 99.3% | 0 | 7.11 |
| Ablation: Adaptive Data rewrites | **50.2%** | 44.6 to 55.8 | 100.0% | 50.5% | 1 | 11.03 |

Exact last day counts every case; an unparseable answer is wrong. Dangerous error: a later last day than the law gives, or "in time" when the case is late.

### Against the 9 hosted models (same 299 cases, same scorer)

| Rank | Model | Exact last day |
|---|---|---|
| 1 | PARISIMA 4B, verified 1,927 (4B, runs on a laptop) | 99.7% |
| 2 | PARISIMA 4B, verified 1,390 (4B, runs on a laptop) | 94.3% |
| 3 | DeepSeek V4 Flash (hosted API) | 58.2% |
| 4 | Ablation: Adaptive Data rewrites (4B, runs on a laptop) | 50.2% |
| 5 | Qwen3.5-397B (hosted API) | 49.8% |
| 6 | Nemotron SEA-LION 120B (hosted API) | 44.1% |
| 7 | Gemma-4-31B (hosted API) | 39.1% |
| 8 | GLM-5.3-flash (hosted API) | 38.1% |
| 9 | Qwen SEA-LION v5 397B (hosted API) | 36.8% |
| 10 | GLM-5.2 (hosted API) | 26.8% |
| 11 | Gemma-4-26B (hosted API) | 18.1% |
| 12 | Qwen3.8-27B (hosted API) | 5.7% |
| 13 | Qwen3.5-4B base (untrained) (4B, runs on a laptop) | 0.0% |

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

### Real judgments (8 accounts written from Supreme Court and Delhi High Court cases)

| Model | Agrees with the court | Guard asked to confirm | Wrong and not caught |
|---|---|---|---|
| Qwen3.5-4B base (untrained) | 0 of 8 | 8 | 0 |
| PARISIMA 4B, verified 1,390 | 1 of 8 | 6 | 1 |
| PARISIMA 4B, verified 1,927 | 2 of 8 | 7 | 0 |
| Ablation: Adaptive Data rewrites | 3 of 8 | 7 | 0 |

<!-- HEADTOHEAD:END -->
