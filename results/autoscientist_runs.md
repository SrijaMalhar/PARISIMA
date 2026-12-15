# AutoScientist runs: every result, including the bad ones

Pulled from the Adaption API (`/datasets/{id}/finetune/jobs`, `evaluation_results`) on 13 Dec 2026, 16:30 IST. Each row is one finished training job. Adaption scores a job by having a judge model compare the fine-tuned model with its base on the dataset's own held-out rows. "Win rate" here is Adaption's `finetuned_model_win_rate`: (wins + ties/2) over valid samples.

This is a judge's preference, not legal accuracy. The number that decides which reader is released is the exact last day on PARISIMA-Bench, scored by the Reckoner (`results/headtohead_summary.md`).

| Job | Base model | Training data | Held-out rows | Fine-tuned wins | Base wins | Ties | Win rate | Judge |
|---|---|---|---|---|---|---|---|---|
| 0847bf0a | Qwen3.5 4B | verified 1,927 rows (later run, not released) | 182 | 144 | 2 | 36 | **89.0%** | Gemini 3.1 Pro |
| 40f276ba | Qwen3.5 2B | verified 1,927 rows | 182 | 134 | 1 | 47 | **86.5%** | Gemini 3.1 Pro |
| 642b7b82 | Gemma 3 4B PT | verified 1,927 rows | 182 | 181 | 0 | 0 | 100% (1 generation failed) | GPT-5.4 |
| 389e3fd5 | Qwen3 4B Base | verified 1,927 rows | 182 | 61 | 48 | 63 | 53.8% (10 generations failed) | Gemini 3.1 Pro |
| e67c2d11 | Qwen3.5 4B | earlier 1,927-row run | 182 | 86 | 29 | 67 | 65.7% | Gemini 3.1 Pro |
| ae4d56db | Qwen3.5 4B | verified 1,927 rows (**released reader**, 99.7% exact last day) | 182 | 83 | 25 | 74 | 65.9% | Gemini 3.1 Pro |
| a924cc8c | Qwen3.5 4B | earlier 1,927-row run | 182 | 64 | 42 | 76 | 56.0% | Gemini 3.1 Pro |
| 5f8e4221 | Qwen3.5 4B | 1,390 verified rows + Hindi, Bengali, Marathi, Tamil, Telugu translations (8,310) | 206 | 25 | 136 | 45 | 23.1% | Gemini 3.1 Pro |
| 70ddc8f8 | Qwen3.5 4B | same 8,310 rows (AutoScientist's second trial) | 206 | 13 | 129 | 64 | 21.8% | Gemini 3.1 Pro |
| ab388ea4 | Qwen3.5 4B | same 8,310 rows (third trial) | 206 | 8 | 144 | 54 | 17.0% | Gemini 3.1 Pro |
| ca67fd9a | Qwen3.5 4B | 1,390 verified rows + Gujarati, Punjabi, Urdu translations (5,553) | 177 | 36 | 98 | 43 | 32.5% | Gemini 3.1 Pro |
| 4fc330fb | Qwen3.5 4B | 1,390 verified rows grown to 19,131 by Adaption Expand (related tasks and other-domain data) | 183 | 4 | 164 | 15 | 6.3% | Gemini 3.1 Pro |

Two more jobs were still running at the time (a second trial on the 5,553 rows and on the 19,131 rows), and two Qwen3 4B Base trials failed on Adaption's side.

## What this says

1. **The verified English-led 1,927 rows win clearly.** Both the 4B (89.0%) and the 2B (86.5%) beat their bases on nearly every held-out row. The 2B is within 2.5 points of the 4B, which matters for running PARISIMA on a laptop.
2. **More data was not better data.** Translations of the 1,390 verified rows (5,553 and 8,310 rows) and Adaption's Expand to 19,131 rows all lost to the untrained base in the judge's eyes (6% to 33%). Three separate trials on the 8,310 rows agree (17% to 23%), so this is not one unlucky run. The likely reason is that the expanded sets dilute the one exact skill PARISIMA needs (copy the dates, pick the article, invent nothing) with rows the judge sees as weaker answers. PARISIMA therefore keeps training on verified rows and treats every expansion as an experiment that must earn its place.
3. **The base model matters.** Qwen3 4B Base, trained on the same rows, reached only 53.8%. The Gemma 3 4B result (100%) used a different judge (GPT-5.4) and a base model that is a raw pretrained checkpoint, so it is not comparable with the Qwen rows and is not used to pick a reader.

None of these numbers replaces the exact-last-day test. Each candidate that looks good here is scored on PARISIMA-Bench, PARISIMA-Bench Hard and the real-judgment accounts on Kaggle before it is recommended.
