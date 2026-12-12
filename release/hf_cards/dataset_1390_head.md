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

**Which columns to train on.** Use `prompt` and `completion`, the verified pairs. The `enhanced_prompt` and `enhanced_completion` columns are Adaption's Adaptive Data rewrites: Adaption Visualize showed they changed or erased the legal article in 34% of rows of the 1,390-row set, so PARISIMA was trained on the originals. `reasoning_trace` and the checklist columns come from the same rewrite run.

**Leakage.** All 3,317 rows of both PARISIMA training sets were checked against the 299 PARISIMA-Bench accounts: 0 identical accounts and no account with more than 20% of its word 8-grams in the test set ([audit](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/decontamination_audit.md)).

---

*Adaption's quality report follows.*

