---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
pipeline_tag: text-generation
language: [en, hi, mr, ta, te, kn, bn]
tags: [legal, india, limitation-act, information-extraction, lora, peft, adaption, autoscientist, parisima]
datasets: [Srija9632/adaption-indian-civil-dispute-extraction, Srija9632/parisima-bench]
model-index:
- name: PARISIMA Limitation Reader 4B (1,927 verified rows)
  results:
  - task:
      type: text-generation
      name: "Limitation deadline: exact last day via the Reckoner"
    dataset:
      type: Srija9632/parisima-bench
      name: "PARISIMA-Bench, 299 held-out synthetic accounts"
      split: test
    metrics:
    - type: accuracy
      name: Exact last day
      value: 99.7
  - task:
      type: text-generation
      name: "Limitation verdict on real judgments"
    dataset:
      type: Srija9632/parisima-bench
      name: "PARISIMA-Bench, 23 accounts from real judgments"
      split: real
    metrics:
    - type: accuracy
      name: Verdict agrees with the court
      value: 34.8
    - type: accuracy
      name: Exact last day
      value: 17.4
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="100" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA Limitation Reader 4B

**Is it too late to go to court? The model reads the client's words. The Limitation Act, 1963 does the counting.**

[Live demo](https://srijamalhar.github.io/PARISIMA/) · [GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Offline GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) · [Training data](https://huggingface.co/datasets/Srija9632/adaption-indian-civil-dispute-extraction) · [Kaggle model](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a)
</div>

**The recommended PARISIMA reader.** A LoRA adapter on Qwen3.5-4B, trained with Adaption AutoScientist on 1,927 engine-verified rows. It reads a client's account of an Indian civil dispute in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali and writes a case file (JSON). It never computes a date: a deterministic engine, the **Reckoner**, counts the days the way the Act does, after a **grounding guard** checks that every date and the court named are really in the client's words.

## Results

| Test | This model | For comparison |
|---|---|---|
| **PARISIMA-Bench**, 299 held-out synthetic accounts, 7 languages: exact last day | **99.7%** (298 of 299; 95% CI 98.1 to 99.9) | Base Qwen3.5-4B 0.0%. Best of 9 large hosted models: DeepSeek V4 Flash 58.2% (CI 52.5 to 63.6) |
| Same 299, paired exact McNemar test | fixed 298 cases, broke 0 (p = 3.9e-90) | vs DeepSeek V4 Flash: 124 only this model right, 0 only DeepSeek (p = 9.4e-38) |
| With the grounding guard | 258 deadlines given, **all 258 right**, 0 dangerous | This model's 4-bit GGUF on a CPU: 245 given, all 245 right. Untrained base Qwen3.5-4B: 0 deadlines given at all (10 of its 299 answers were not readable as a case file) |
| Every date moved by 400 to 2,400 days (105 accounts) | 99.0% before, 98.1% after | 1,390-row reader: 94.3% before and after. Ablation on Adaptive Data rewrites: 47.6% → 49.5%. Untrained base: 0.0% either way |
| One irrelevant dated sentence added (129 English accounts) | 100.0% before, 100.0% after | 1,390-row reader: 93.0% before and after. Ablation on Adaptive Data rewrites: 48.1% → 54.3%. Untrained base: 0.0% either way |
| **Real judgments**: 23 accounts written from Supreme Court and Delhi High Court cases | **verdict agrees with the court in 8 of 23** (34.8%, CI 18.8 to 55.1); exact last day 4 of 23 | Untrained base Qwen3.5-4B: 0 of 23 (no usable case file). 1,390-row reader: 7 of 23. This model's 4-bit GGUF on a CPU: 10 of 23 verdicts, 8 of 23 exact (within the noise of 23 accounts) |

**A fair baseline.** The 0.0% above is the untrained base model given the prompt this reader was trained on. Told the rules instead (all 16 articles with their periods and triggers, the sections that change the count, three worked examples from the training rows), the same base model reaches **38.8%** exact last day on the same 299 accounts, and this reader's 4-bit build reaches 95.7% on the same machine: 175 cases only the trained reader gets right against 5 the other way, exact McNemar p = 2e-45.

**Outside the 16 articles.** On 30 accounts whose disputes the engine does not cover (mortgage redemption, execution of a decree, arbitration, cheque bouncing, writ, probate, insolvency, labour), no deadline reached the lawyer in **26 of 30**; the guard stopped 25 and the engine 1. The 4 that got through are named in [`results/out_of_scope.md`](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/out_of_scope.md).

**Read the last row as the honest limit.** PARISIMA-Bench was built by the same engine-plus-writer pipeline as the training data (with 0 shared accounts: [leakage audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)), so 99.7% measures the task as specified, not real lawyer prose. The 23 real-judgment accounts were written only from the facts of real judgments, were never used in training, and are a different distribution: long, with dates that do not matter. On them the model still reads the dates well (filing date right in 22 of 23, start date in 13 of 23); what fails is the legal classification (right article in 12 of 23). The grounding guard held back 14 of the 23 answers for a lawyer to confirm. Of the 9 deadlines it let through, 4 were exact; of the other 5, 3 still gave the court's verdict, and 2 said "late" where the court found the suit in time. None told a client they still had time when the court said they were late. Every answer, account by account: [`results/real_judgments.md`](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/real_judgments.md).

## Quick start (tested on a CPU)

```bash
pip install -U torch transformers peft accelerate huggingface_hub
```

```python
import json, sys, torch, transformers
from huggingface_hub import hf_hub_download
from peft import PeftModel

REPO = "Srija9632/adaption_indian_civil_dispute_extract"
for f in ("prompts.py", "reckoner.py", "guard.py"):          # the exact prompt, the engine and the guard
    sys.path.insert(0, hf_hub_download(REPO, f).rsplit("/", 1)[0])
from prompts import READER_INSTRUCTIONS
from reckoner import reckon
from guard import check

# The adapter was trained on Qwen3_5ForConditionalGeneration. AutoModelForCausalLM names the layers
# differently, so PEFT would attach nothing and you would be running the untrained base model.
Cls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
tok = transformers.AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")
model = Cls.from_pretrained("Qwen/Qwen3.5-4B", dtype=torch.bfloat16, device_map="auto")
model = PeftModel.from_pretrained(model, REPO).eval()

# A client's account, written from the facts of Harcharan Singh v. Sunil Sarin (Delhi High Court).
account = ("On 10.12.1994 I gave Sunil a loan of Rs 5 lakh by cheque, for one year at 12% interest, so he had to "
           "return it by 10.12.1995. He did not return the principal. Instead he gave me a cheque of Rs 60,000 for "
           "one year's interest, dated 04.01.1996, and it was credited to my account on 06.01.1996. After that nothing "
           "came. My lawyer sent him a legal notice on 17.12.1998 demanding the money. I filed my suit for recovery on "
           "06.01.1999, and I am writing to you the same day. Am I in time?")

text = tok.apply_chat_template([{"role": "user", "content": READER_INSTRUCTIONS + "\n\nClient's account:\n" + account}],
                               tokenize=False, add_generation_prompt=True, enable_thinking=False)
enc = tok(text, return_tensors="pt").to(model.device)
out = model.generate(**enc, max_new_tokens=512, do_sample=False)
case = json.loads(tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True))

if check(case, account)["ok"]:                                # no deadline unless the facts are in the client's words
    r = reckon(case).to_dict()
    print(r["verdict"], r["last_day"]); print("\n".join(r["reasons"]))
else:
    print("Ask the lawyer to confirm:", check(case, account)["problems"])
```

Output (run on a 4-core CPU with the released weights):

```
late 1999-01-04
Article 113: 3 years from 10.12.1995 (right to sue accrued), first day excluded under s.12(1).
04.01.1996: part payment with written record before expiry; s.19 starts a fresh period, new last day 04.01.1999.
Filed 06.01.1999: 2 days late.
s.3: a late suit must be dismissed even if no one objects; s.5 condonation is not available for suits.
```

The Delhi High Court also held the suit barred: the part payment restarted the clock, and the suit came two days too late. This is one of the accounts the model gets exactly right; across all 23 real-judgment accounts it agrees with the court in 8 (see Results). For a laptop with no GPU, use the [4-bit GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF) with llama.cpp or Ollama.

## Training data

1,927 synthetic cases built **structure first**: the Reckoner generated each case file and its label, Qwen3.5-397B on Adaption wrote the client's account from it, and every date in every account was checked against the case file character for character. Languages (measured on every row): English 757, Telugu 216, Hindi 207, Marathi 206, Tamil 195, Kannada 189, Bengali 157. 16 Schedule articles. No real people.

**Why Adaption's report below says 1,555 rows.** AutoScientist sets aside part of the uploaded rows for its own validation and judge test (182 rows) and trains on the rest: 1,555 of the 1,927.

**Adaptive Data, measured.** The training set also carries Adaption's Adaptive Data rewrites (`enhanced_completion`). An AI judge preferred a model trained on the rewrites (89.1% win rate against 68.6% for the verified answers), but the Reckoner shows the rewrites changed the legal outcome in 690 of the 1,927 rows (35.8%), and that model scored 50.2% exact last day against 94.3%. So this model was trained on the verified answers. [Chart and row-level audit](https://github.com/SrijaMalhar/PARISIMA#adaptive-data-what-the-judge-missed-and-the-engine-caught).

## Training

Adaption AutoScientist (job `ae4d56db`), SFT, LoRA r 32, alpha 64, dropout 0, all attention and MLP projections, learning rate 1e-4, cosine schedule, 3 epochs. Base `Qwen/Qwen3.5-4B`, Apache-2.0.

## Two kinds of score, and which one matters

| Score | Value | What it measures |
|---|---|---|
| Exact last day on PARISIMA-Bench | **99.7%** | Whether a client gets the right deadline. Scored by the Reckoner, no judgement involved |
| AutoScientist in-distribution win rate | 65.9% (83 wins, 25 losses, 74 ties of 182 held-out rows, ties as half) | An AI judge (Gemini 3.1 Pro) preferring this model's answer to the base model's |
| Adaption's broader legal-domain win rate (in the report below) | 28% | The same kind of judge on general legal prompts this reader was never trained for |

The two win rates are preferences of an AI judge, not legal accuracy, and the Adaptive Data result above shows how far they can drift from it.

## Limits

Covers 16 of the Schedule's 137 articles and sections 3, 4, 6/8, 12, 14, 18 and 19, plus the Supreme Court's COVID-19 exclusion (15.03.2020 to 28.02.2022). Strong on accounts like its training data, much weaker on real lawyer prose (see Results). The Reckoner follows mainstream readings of the Act, and courts can differ. A research prototype, not legal advice: a lawyer must confirm any deadline.

## Licence

Weights: Apache-2.0, the same as the base model. Code (Reckoner, guard, prompts): Apache-2.0. Datasets and benchmark: CC BY 4.0.

Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.

---

## Training report from Adaption AutoScientist

![Training metrics](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract/resolve/main/training-metrics.png)

```json
{
  "job_id": "ae4d56db-effc-4110-89a2-5b076a108adb",
  "training_experiment_id": "743ff8f8-0852-4705-8772-0fe5ec95c1e1",
  "original_model_name": "Qwen/Qwen3.5-4B",
  "trained_model_name": "adaption_indian_civil_dispute_extract",
  "training_method": "sft",
  "training_type": "lora",
  "data_format": "chat",
  "hyperparams": {"lora_r": 32, "lora_alpha": 64, "lora_dropout": 0, "n_epochs": 3, "learning_rate": 0.0001,
                  "lr_scheduler_type": "cosine", "warmup_ratio": 0.03, "weight_decay": 0.01, "train_on_inputs": "false",
                  "lora_trainable_modules": "k_proj,up_proj,o_proj,q_proj,down_proj,v_proj,gate_proj"}
}
```

Trained on 1,555 rows (legal, 100%). Win rate against the base model on Adaption's broader legal-domain test: 28%.

![Win rates](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract/resolve/main/win-rates.png)
