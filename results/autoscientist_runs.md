# Every AutoScientist run

All 22 training runs on the account, written from the Adaption API by `eval/autoscientist_runs.py`, so this list cannot drift from what was actually run. The win rate is Adaption's own judge (Gemini 3.1 Pro) comparing the trained model with the base model on the dataset's held-out rows, with ties counted as half: it is a preference, not legal accuracy. Which reader is released is decided by the exact last day on PARISIMA-Bench ([`results/headtohead_summary.md`](headtohead_summary.md)) and on the real-judgment accounts ([`results/real_judgments.md`](real_judgments.md)).

| Run | Date | Base model | Training data | Rows | Answers trained on | LoRA r | Epochs | LR | Judged win rate | What it was for |
|---|---|---|---|---|---|---|---|---|---|---|
| `8abf5e76` | 11 Dec | Qwen/Qwen3.5-4B | `parisima_casefiles_v2` | 2000 | - | - | - | - | 1.9% | 2,000 Invent rows, the first attempt. 1.9% judged win rate. |
| `18f71f8a` | 11 Dec | Qwen/Qwen3.5-4B | `indian_civil_case_extraction` | 1390 | as uploaded | 64 | 3 | 0.0002 | 68.5% | **Released first**: the 1,390-row reader. 94.3% exact last day on PARISIMA-Bench. |
| `743ff8f8` | 11 Dec | Qwen/Qwen3.5-4B | `indian_civil_dispute_extraction` | 1927 | as uploaded | 32 | 3 | 0.0001 | 65.9% | **Released, recommended**: the 1,927-row reader. 99.7% exact last day on PARISIMA-Bench. |
| `106d50d5` | 12 Dec | Qwen/Qwen3.5-4B | `parisima_invent_scale_a` | 5000 | - | 8 | 1 | 3e-05 | 48.9% | 5,000 Adaption Invent rows. Quality beat quantity: about 1,400 verified rows did better. |
| `164eb88e` | 12 Dec | Qwen/Qwen3.5-4B | `indian_civil_case_extraction` | 1390 | Adaptive Data rewrites | 16 | 3 | 5e-05 | 89.1% | **The Adaptive Data ablation**: the same 1,390 cases trained on Adaption's rewritten answers (`fused_generation`) instead of the engine-verified ones. Judged 89.1%, the highest of any PARISIMA run, and 50.2% exact last day against 94.3% for the verified rows of the same cases. |
| `78e5f383` | 12 Dec | Qwen/Qwen3.5-4B | `indian_civil_dispute_extraction` | 1927 | Adaptive Data rewrites | 16 | 3 | 5e-05 | 89.0% | The 1,927-row twin of the ablation, also trained on the rewrites. Judged 89.0%, never scored on the benchmark, not released. |
| `e5dcc7b8` | 12 Dec | openai/gpt-oss-120b | `indian_civil_case_extraction` | 1390 | as uploaded | 4 | 1 | 5e-05 | 44.8% | Size study: a 120B model. Scoring it on the benchmark needs hardware beyond the free tier, so it is reported as trained, not as a result. |
| `6e8a386b` | 12 Dec | Qwen/Qwen3.5-4B | `indian_civil_dispute_extraction` | 13475 | as uploaded | 64 | 3 | 1e-05 | 75.1% | 10-language reader on the verified rows plus their translations (Adaption Expand). Judged 25 before training to 75 after, on that dataset's own held-out rows. Translations changed the words, not the facts, and this reader was not released. |
| `a8879d9d` | 13 Dec | Qwen/Qwen3.5-2B | `indian_civil_dispute_extraction` | 1927 | as uploaded | 16 | 3 | 5e-05 | 86.5% | Size study: the same verified rows on Qwen3.5-2B. The 2B export is on the `qwen3.5-2b` branch of the model repo. |
| `4934ac9a` | 13 Dec | google/gemma-3-4b-pt | `indian_civil_dispute_extraction` | 1927 | as uploaded | 32 | 4 | 5e-05 | 100.0% | Size study: Gemma-3-4B. A 100% judged win rate on that dataset's held-out rows, which is exactly why a judged win rate is not released as accuracy. |
| `8e8b5ee6` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_case_extraction` | 8310 | - | 32 | 4 | 1e-05 | 23.1% | Experiment; not released. |
| `f624a128` | 13 Dec | Qwen/Qwen3-4B-Base | `indian_civil_dispute_extraction` | 1927 | Adaptive Data rewrites | 32 | 4 | 5e-05 | 53.8% | Size study: Qwen3-4B-Base, the previous generation of the same size. |
| `2f9184ee` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_case_extraction` | 5553 | - | 32 | 4 | 1e-05 | 32.5% | Experiment; not released. |
| `e2365b66` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_case_extraction` | 19131 | - | 32 | 10 | 0.0002 | 7.4% | Experiment; not released. |
| `a36cb489` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_dispute_extraction` | 1927 | as uploaded | 16 | 3 | 5e-05 | 67.6% | The verified 1,927 rows again at a smaller rank, as a check on the recipe. Not released. |
| `b52aecfc` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_limitation_extraction` | 2920 | as uploaded | 64 | 3 | 0.0001 | 66.8% | Experiment; not released. |
| `90fb5a2f` | 13 Dec | Qwen/Qwen3.5-4B | `indian_civil_limitation_extraction` | 993 | as uploaded | 64 | 3 | 5e-05 | 61.2% | Experiment; not released. |
| `515f0934` | 15 Dec | Qwen/Qwen3.5-4B | `parisima_verified1927_plus_hard993` | 2920 | - | 16 | 1 | 1e-05 | 77.8% | Candidate: 1,927 verified rows plus 993 hard ones. Rejected on the measured result (results/candidates.md). |
| `cd819865` | 15 Dec | Qwen/Qwen3.5-4B | `parisima_adaptive_gated_1927` | 1927 | - | 16 | 1 | 5e-05 | 83.7% | Candidate: Reckoner-gated Adaptive Data rewrites. Rejected on the measured result. |
| `342d7cef` | 16 Dec | Qwen/Qwen3.5-4B | `parisima_verified1927_plus_hard993` | 2920 | - | 32 | 3 | 0.0001 | 60.0% | The same candidate retrained with the released reader's recipe. 95.0% exact last day, still behind 99.7%. Not released. |
| `22138d0f` | 16 Dec | Qwen/Qwen3.5-4B | `parisima_adaptive_gated_1927` | 1927 | - | 32 | 3 | 0.0001 | 65.8% | The gated-rewrites candidate retrained with the released recipe. 90.0% exact last day. Not released. |
| `efebd2fa` | 18 Dec | Qwen/Qwen3.5-9B | `indian_civil_dispute_extraction` | 1927 | - | 32 | 3 | 0.00015 | 85.2% | Size study: Qwen3.5-9B on the same 1,927 verified rows as the released 4B reader. 85.16% judged (above the released 4B's 65.9%, below the Adaptive Data ablation's 89.1%). Released as a size-study adapter; not scored on the 299-case benchmark before submission. |

Every run finished. The two readers in the released stack are `18f71f8a` (1,390 rows) and `743ff8f8` (1,927 rows, recommended); nothing else here is released, and each row says why.
