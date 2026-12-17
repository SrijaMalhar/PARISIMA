---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
language: [en, hi, mr, ta, te, kn, bn]
tags: [legal, india, limitation-act, information-extraction, lora, adaption, PARISIMA]
datasets: [Srija9632/adaption-indian-civil-case-extraction, Srija9632/parisima-bench]
pipeline_tag: text-generation
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="110" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA Limitation Reader 4B

**Is it too late to go to court? The model reads the client's words. The Limitation Act, 1963 does the counting.**

[Live demo](https://srijamalhar.github.io/PARISIMA/) · [GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Offline GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) · [Training data](https://huggingface.co/datasets/Srija9632/adaption-indian-civil-case-extraction)
</div>


> **Newer and better:** the [1,927-row PARISIMA reader](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) gets 99.7% exact last day on all 299 held-out cases, against 94.3% for this one. Use that one.

## What it does

A client describes an Indian civil dispute in their own words, in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. This LoRA adapter on Qwen3.5-4B reads the account and writes a **case file** (JSON): proceeding, Schedule article, the event that starts time running, events that pause or restart the clock (signed acknowledgments, part payments, time in the wrong court, certified-copy time, legal disability), filing date, as-of date and missing facts.

It never computes a deadline. The **PARISIMA Reckoner**, a deterministic engine for 16 Schedule articles, sections 3 to 19 and the Supreme Court's COVID-19 order, does that; a **grounding guard** first checks that every date and the appeal court named in the case file are really in the client's words. If a needed date is missing, the system asks instead of guessing.

## Results

| Measure | Result |
|---|---|
| Exact last day, 49 accounts (7 per language), 4-bit GGUF on a 4-thread CPU | **95.9%** (best of 9 large hosted models on the same 49: 59.2%) |
| Article right / valid JSON (same 49) | 91.8% / 100% |
| Dangerous errors (a deadline later than the law allows) | **0** |
| With the grounding guard | 46 of 46 answers correct, 3 held for a lawyer (116(a) vs 116(b)) |
| AutoScientist win rate against the base model | 68.6% (59 wins, 13 losses, 52 ties on 124 held-out rows) |
| Base vs trained on all 299 PARISIMA-Bench cases, exact McNemar | running on Kaggle CPUs; added here when it finishes |

How the 9 hosted models did on all 299 cases (58.2% at best), and why letting an engine count cut their dangerous errors from 201 to 33, is in the [GitHub README](https://github.com/SrijaMalhar/PARISIMA#results).

## Training data

1,390 synthetic cases built **structure first**: the Reckoner generated each case file and its label, Qwen3.5-397B on Adaption wrote the client's account from it, and every date in every account was checked against the case file character for character. No real people.

The original verified answers were used. Adaption's Adaptive Data rewrites changed or erased the legal article in 34% of rows (found with Adaption Visualize, 473 of 1,390), so they were left out. A **full decontamination audit** of all 3,317 published training rows against the 299 test accounts found 0 identical accounts and no account with more than 20% of its word 8-grams in the test set ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).

## Training

Adaption AutoScientist, base `Qwen/Qwen3.5-4B` (`Qwen3_5ForConditionalGeneration`), LoRA r 64, alpha 128, instruction tuning; the best round is published.

## How to use

```python
import torch, transformers
from peft import PeftModel

base = "Qwen/Qwen3.5-4B"
tok = transformers.AutoTokenizer.from_pretrained(base)
Cls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
model = Cls.from_pretrained(base, dtype=torch.bfloat16, device_map="auto")   # the class the adapter was trained on
model = PeftModel.from_pretrained(model, "Srija9632/adaption_indian_civil_case_extraction").eval()

from prompts import READER_INSTRUCTIONS as instructions            # prompts.py from the GitHub repo
text = tok.apply_chat_template([{"role": "user", "content": instructions + "\n\nClient's account:\n" + account}],
                               tokenize=False, add_generation_prompt=True, enable_thinking=False)
out = model.generate(**tok(text, return_tensors="pt").to(model.device), max_new_tokens=512, do_sample=False)
case_file = tok.decode(out[0], skip_special_tokens=True).split("</think>")[-1]
# then: guard.check(case, account) and reckoner.reckon(case) from the repo
```

To run it with no GPU and no internet, use the [GGUF build](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) with llama.cpp or Ollama and `offline/parisima_offline.py`.

## Limits

Covers 16 of the Schedule's 137 articles. The test accounts are synthetic and checked for dates; real accounts will be messier, which is why the guard holds back any deadline it cannot ground. The Reckoner follows mainstream readings of the Act, and courts can differ. A research prototype, not legal advice: a lawyer must confirm any deadline.

Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.

## Head-to-head results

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

Scored by `eval/real_judgments_score.py`; every answer, account by account, is in [`results/real_judgments.md`](../results/real_judgments.md).

| Model | Verdict agrees with the court | Exact last day | Right article | Held back by the guard | Wrong deadlines let through |
|---|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | 0 of 23 (0.0 to 14.3) | 0 of 23 | 2 of 23 | 23 | 0 |
| PARISIMA 4B, verified 1,390 | 7 of 23 (15.6 to 50.9) | 5 of 23 | 11 of 23 | 15 | 4 |
| PARISIMA 4B, verified 1,927 | 8 of 23 (18.8 to 55.1) | 4 of 23 | 12 of 23 | 14 | 5 |
| PARISIMA 4B, verified 1,927, 4-bit GGUF on a CPU | 10 of 23 (25.6 to 63.2) | 8 of 23 | 9 of 23 | 11 | 4 |
| Ablation: Adaptive Data rewrites | 5 of 23 (9.7 to 41.9) | 2 of 23 | 9 of 23 | 20 | 2 |

<!-- HEADTOHEAD:END -->
