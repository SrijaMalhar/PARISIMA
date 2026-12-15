---
license: cc-by-4.0
language: [en, hi, mr, ta, te, kn, bn]
pretty_name: PARISIMA training data (1,927 engine-verified rows)
size_categories: [1K<n<10K]
task_categories: [text-generation]
tags: [legal, india, limitation-act, information-extraction, instruction-tuning, adaption, parisima]
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="100" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA training data: 1,927 engine-verified rows

[GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Model trained on it](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) · [Live demo](https://srijamalhar.github.io/PARISIMA/)
</div>

Each row pairs a client's account of an Indian civil dispute (English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali) with the case file a reader model should write: proceeding, Schedule article of the Limitation Act, 1963, the event that starts time running, events that pause or restart the clock, filing date and missing facts.

**Built structure first, so every label is correct by construction.** The PARISIMA Reckoner generated each case file and computed its answer; Qwen3.5-397B on Adaption wrote the account from that case file; every date in every account was checked against the case file character for character, and failing rows were thrown away. No real people.

**Which columns to train on.** Use `prompt` and `completion`, the verified pairs. The `enhanced_prompt` and `enhanced_completion` columns are Adaption's Adaptive Data rewrites. Checked row by row with the Reckoner, the rewrites change or erase the legal article in 633 (32.8%) rows and change the legal outcome (status, verdict or last day) in 690 of the 1,927 rows (35.8%), so PARISIMA was trained on the originals. An AI judge still preferred a model trained on the rewrites; the exact last day did not ([chart and audit](https://github.com/SrijaMalhar/PARISIMA#adaptive-data-what-the-judge-missed-and-the-engine-caught)). `reasoning_trace` and the checklist columns come from the same rewrite run.

**Languages, counted row by row** from the text of each account: English 757, Telugu 216, Hindi 207, Marathi 206, Tamil 195, Kannada 189, Bengali 157. The answers (`completion`) are JSON in English by design, which is what Adaption's automatic language tag below reads.

**Leakage.** All 3,317 rows of both PARISIMA training sets were checked against the 299 PARISIMA-Bench accounts: 0 identical accounts and no account with more than 20% of its word 8-grams in the test set ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).

---

*Adaption's quality report follows.*


![banner](https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/8243fffa-bafd-481e-8ec1-da33aa715dd4.png)

This dataset is a remastered version prepared using [Adaption's](https://adaptionlabs.ai/app/auth) Adaptive Data platform.

# adaption-indian_civil_dispute_extraction

This dataset contains multilingual client accounts of Indian civil disputes in English, Hindi, Marathi, Tamil, Telugu, Kannada and Bengali. Each sample pairs a narrative prompt with a structured JSON completion that extracts key legal entities such as proceeding type, limitation act article, trigger events, and relevant dates. The data is designed for training models to parse unstructured legal narratives into standardized case file formats without computing deadlines.

### Dataset size

There are 1,927 data points in this dataset. This is an instruction tuning dataset.

### Quality of Remastered Dataset

The final quality is A, with a relative quality improvement of 2.2%.

### Domain
- Legal (100%)

### Language
- Measured on the client accounts, row by row: English 757, Telugu 216, Hindi 207, Marathi 206, Tamil 195, Kannada 189, Bengali 157 (`tools/language_counts.py` in the GitHub repo). Adaption's automatic tag said English only, because it reads the English JSON answers.

### Tone
- Technical (86%)
- Objective (8%)
- Professional (6%)

### Evaluation Results

- **Quality Gains:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/385213d7-8246-441c-a87b-49e4216ded0c.png" alt="QualityGains" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />

- **Grade Improvement:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/d7318a8c-4ff8-4a23-93f3-8e574969b2c8.png" alt="Grade" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />

- **Percentile Chart:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/ae1aef27-a401-4b2f-b195-34dd12731168.png" alt="Percentile Chart" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />
