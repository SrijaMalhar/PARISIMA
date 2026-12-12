# The offline 4B against hosted models, same 49 cases

The offline notebook ran the PARISIMA reader as a 2.74 GB Q4_K_M GGUF on a 4-thread Kaggle CPU (no GPU) over 49 cases from PARISIMA-Bench, 7 per language. Every hosted model below was scored on the same 49 case ids from its run on the full 299.

| System | Exact last day (49 cases) |
|---|---|
| **PARISIMA reader 4B, offline Q4 GGUF on CPU + Reckoner** | **95.9%** |
| deepseek-v4-flash (reader) | 59.2% |
| deepseek-v4-flash (direct) | 44.9% |
| nemotron-SEA-LION-v4.8-120b-a12b (direct) | 40.8% |

"reader" means the hosted model wrote the case file and the Reckoner counted; "direct" means the model computed the date itself. The best hosted model scores 58.2% on all 299 cases, so these 49 are a fair sample.

## With the grounding guard

- Answered: 46 of 49, and all 46 were the exact last day.
- Held back for the lawyer to confirm: 3. All 3 are appeals where the account names the High Court but the model chose Article 116(b) (30 days) instead of 116(a) (90 days); the guard's G4 check stopped each one.
- Wrong deadlines shown to a lawyer: **0**. Deadlines giving more time than the law allows: **0**.

Speed: 44.9 seconds a case on 4 CPU threads (5.6 tokens a second generated). Article accuracy 91.8%, valid JSON 100%.

The 116(a)/116(b) slip appeared in Bengali, Hindi and Telugu accounts. It is the reason `parisima_indic_appeals_c` was invented (2,720 appeal accounts where the court named is the only clue) and the target of the preference pairs.
