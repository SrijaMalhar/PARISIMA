---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
language: [en, hi, mr, ta, te, kn, bn]
tags: [legal, india, limitation-act, information-extraction, lora, peft, adaption, autoscientist, parisima]
datasets: [Srija9632/adaption-indian-civil-dispute-extraction, Srija9632/parisima-bench]
---

<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="100" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA Limitation Reader 4B, 1,927-row variant

[Live demo](https://srijamalhar.github.io/PARISIMA/) · [GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Released reader (1,390 rows)](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench)
</div>

The second PARISIMA reader: the same task and prompt as the [released reader](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction), trained on 1,927 engine-verified rows. It reads a client's account of an Indian civil dispute (English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali) and writes a case-file JSON; the deterministic Reckoner computes the deadline, after a grounding guard checks the facts against the account. It is kept for comparison; the 1,390-row reader is the one released for use.

**Two win rates, one comparison.** The PARISIMA docs quote 65.9% for this model: (83 wins + 74 ties / 2) / 182 held-out rows, judged by Gemini 3.1 Pro. Adaption's card below reports a separate legal-domain test set. Neither is legal accuracy; the exact last day on PARISIMA-Bench is, and the base-vs-trained run on all 299 cases is in the [GitHub repo](https://github.com/SrijaMalhar/PARISIMA).

**Loading.** The adapter was trained on `Qwen3_5ForConditionalGeneration`. Load the base with that class (as in the [released reader's card](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction)); `AutoModelForCausalLM` names the layers differently, so PEFT can attach nothing without an error.

A research prototype, not legal advice. Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption.

---

*Adaption's training report follows.*

