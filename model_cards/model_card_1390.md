---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
language: [en, hi, mr, ta, te, kn, bn]
tags: [legal, india, limitation-act, information-extraction, lora, adaption, parisima]
datasets: [Srija9632/adaption-indian-civil-case-extraction, Srija9632/parisima-bench]
pipeline_tag: text-generation
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="110" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA Limitation Reader 4B

**Is it too late to go to court? The model reads the client's words. The Limitation Act, 1963 does the counting.**

[Live demo](https://srijamalhar.github.io/PARISIMA/) · [GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Offline GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) · [Training data](https://huggingface.co/datasets/Srija9632/adaption-indian-civil-case-extraction)
</div>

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
