---
base_model: Qwen/Qwen3.5-4B
library_name: peft
license: apache-2.0
language: [en, hi, mr, ta, te, kn, bn]
tags: [legal, india, limitation-act, ablation, adaption, autoscientist]
---

# PARISIMA ablation: the same cases, trained on Adaptive Data rewrites

This adapter exists to answer one question: **does Adaption's Adaptive Data rewrite make the PARISIMA reader better or worse?**
It was trained on the same 1,390 cases as the main model ([Srija9632/adaption_indian_civil_case_extraction](https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction)),
but on Adaptive Data's "enhanced" completions instead of the engine-verified ones.

**Use the main model, not this one, for anything real.** Adaption Visualize showed that the rewrites changed or erased the legal article in 473 of the 1,390 rows (34%).

| | Verified completions (main model) | Adaptive Data rewrites (this model) |
|---|---|---|
| AutoScientist judged win rate vs base Qwen3.5-4B | 68.6% (59 wins, 13 losses, 52 ties of 124) | 89.1% (98 wins, 1 loss, 25 ties of 124) |
| Exact last day on PARISIMA-Bench (299 cases) | _filled from the Kaggle run_ | _filled from the Kaggle run_ |
| Adaption quality grade of the training data | A (9.0) | B (8.7) |

**Why the two rows can disagree.** The win rate comes from an LLM judge comparing answers on each dataset's own held-out rows. The exact last day comes from running each model's case file through the deterministic Reckoner on the same 299 test cases. Only the second measures whether a client would be given the right deadline.

**Not a one-variable test.** AutoScientist chose the training recipe for each run: r 16, alpha 32, learning rate 5e-5, 3 epochs for this model; r 64, alpha 128, learning rate 2e-4 for the main model. The comparison shows which trained model is safer to use, not the effect of the data alone.

Training: Adaption AutoScientist (SFT, LoRA on `Qwen3_5ForConditionalGeneration`, vision tower excluded). Load it the same way as the main model; see its card.
