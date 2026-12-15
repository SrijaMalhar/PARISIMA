---
license: cc-by-4.0
language: [en, hi, mr, ta, te, kn, bn]
pretty_name: PARISIMA training data (1,390 engine-verified rows)
size_categories: [1K<n<10K]
task_categories: [text-generation]
tags: [legal, india, limitation-act, information-extraction, instruction-tuning, adaption, parisima]
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="100" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA training data: 1,390 engine-verified rows

[GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Model trained on it](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench) · [Live demo](https://srijamalhar.github.io/PARISIMA/)
</div>

Each row pairs a client's account of an Indian civil dispute (English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali) with the case file a reader model should write: proceeding, Schedule article of the Limitation Act, 1963, the event that starts time running, events that pause or restart the clock, filing date and missing facts.

**Built structure first, so every label is correct by construction.** The PARISIMA Reckoner generated each case file and computed its answer; Qwen3.5-397B on Adaption wrote the account from that case file; every date in every account was checked against the case file character for character, and failing rows were thrown away. No real people.

**Which columns to train on.** Use `prompt` and `completion`, the verified pairs. The `enhanced_prompt` and `enhanced_completion` columns are Adaption's Adaptive Data rewrites. Checked row by row with the Reckoner, the rewrites change or erase the legal article in 473 (34.0%) rows and change the legal outcome (status, verdict or last day) in 515 of the 1,390 rows (37.1%), so PARISIMA was trained on the originals. An AI judge still preferred a model trained on the rewrites; the exact last day did not ([chart and audit](https://github.com/SrijaMalhar/PARISIMA#adaptive-data-what-the-judge-missed-and-the-engine-caught)). `reasoning_trace` and the checklist columns come from the same rewrite run.

**Languages, counted row by row** from the text of each account: English 545, Marathi 158, Telugu 157, Hindi 153, Tamil 137, Kannada 126, Bengali 114. The answers (`completion`) are JSON in English by design, which is what Adaption's automatic language tag below reads.

**Leakage.** All 3,317 rows of both PARISIMA training sets were checked against the 299 PARISIMA-Bench accounts: 0 identical accounts and no account with more than 20% of its word 8-grams in the test set ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).

---

*Adaption's quality report follows.*


![banner](https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/ffaaf7a4-6926-4202-9107-57e870f8285a.png)

This dataset is a remastered version prepared using [Adaption's](https://adaptionlabs.ai/app/auth) Adaptive Data platform.

# adaption-indian_civil_case_extraction

This dataset contains multilingual client accounts of Indian civil disputes in English, Hindi, Marathi, Tamil, Telugu, Kannada and Bengali. Each sample pairs a natural language narrative with a structured JSON object extracting key legal entities such as proceeding type, limitation act article, claim summary, and critical dates. The data is designed for training models to perform information extraction and legal case file generation from unstructured text.

### Dataset size

There are 1,390 data points in this dataset. This is an instruction tuning dataset.

### Quality of Remastered Dataset

The final quality is B, with a relative quality improvement of -3.3%.

### Domain
- Legal (100%)

### Language
- Measured on the client accounts, row by row: English 545, Marathi 158, Telugu 157, Hindi 153, Tamil 137, Kannada 126, Bengali 114 (`tools/language_counts.py` in the GitHub repo). Adaption's automatic tag said English only, because it reads the English JSON answers.

### Tone
- Technical (78%)
- Objective (18%)
- Professional (4%)

### Evaluation Results

- **Quality Gains:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/8cf3f634-753e-465f-b66d-8f53509194f0.png" alt="QualityGains" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />

- **Grade Improvement:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/a91d80d1-f46f-4a06-94ee-07f5784483f4.png" alt="Grade" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />

- **Percentile Chart:**
<img src="https://proteus-prod-public.s3.us-east-1.amazonaws.com/temp/822e5716-4410-4d8f-b78a-e60ce429c4ae.png" alt="Percentile Chart" style="max-width: 50%; display: block; margin-left: auto; margin-right: auto;" />
