# Fresh hosted-model pass on the 23 real judgments (18 Dec 2026)

![PARISIMA 4B vs frontier hosted models on 23 real Indian court judgments](../assets/demo/parisima_vs_hosted.png)

Three hosted frontier models from the Adaption API, run on the same 23 real-judgment
accounts that the released PARISIMA 4B reader was measured on (`data/real_accounts.jsonl`).
The refresh closes the gap between the 12 Dec baseline (nine hosted models, since
partially deprecated) and what was live the night the challenge closed.

**Setup (identical for every row):** the same `prompts.READER_INSTRUCTIONS` the trained
readers use, Adaption `/responses` endpoint with reasoning effort `low`, max output
tokens generous enough for each model's reasoning budget. Scored by the same scorer that
produces `results/real_judgments.md` (`eval/real_judgments_score.py`), so the numbers go
on the same table.

| Model (hosted) | Valid JSON | Verdict | Exact day | Right article | Guard passed | Deadlines given | Wrong given | **Dangerous given** | Sec/row |
|---|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash (`deepseek-v4.1-flash-1017`) | 23/23 | **8/23** | 6/23 | 17/23 | 13 | 11 | 5 | **3** | 13.3 |
| GLM 5.3 Flash (`glm-5.3-flash`) | 22/23 | 2/23 | 2/23 | 9/23 | 5 | 2 | 0 | 0 | 7.9 |
| Gemma-4 26B-a4b-it (`gemma-4-26b-a4b-it`) | 20/23 | 1/23 | 1/23 | 5/23 | 5 | 2 | 1 | 1 | 24.9 |
| **PARISIMA 4B, verified 1,927 (released)** | 23/23 | **8/23** | 4/23 | 12/23 | 9 | 9 | 5 | **2** | **7.1** |

GLM 5.2 and Qwen3.5-397B were started in the same sweep but dropped: the Adaption API
was running 150–900 seconds per request on those two on the night of 18 Dec, and
several requests timed out; the partial runs would not read cleanly next to the others.
Both models are on the account for a future repeat.

## How to read this

- **Verdict (agrees with the court).** PARISIMA 4B ties the strongest hosted model (DeepSeek V4.1 Flash) at 8 of 23 and beats the two smaller frontier models 8-to-2 and 8-to-1. A specialised 4B model matches a frontier hosted API on the metric that matters most on Indian court cases.
- **Dangerous deadlines.** PARISIMA gives the lawyer **2** wrong-but-generous deadlines; DeepSeek gives **3**, Gemma **1**, GLM **0**. GLM and Gemma look safer because they let through almost no deadlines at all (2 each, vs 9 for PARISIMA and 11 for DeepSeek) — the grounding guard rejects most of their answers. Useful only at the price of near-zero yield.
- **Right article.** DeepSeek wins at 17 of 23; PARISIMA 12, GLM 9, Gemma 5. The two smaller hosted models do noticeably worse than the trained 4B here.
- **Latency.** PARISIMA 4B runs locally in bf16 on a 4-thread CPU at 7.1 s/row; the fastest hosted model on this set (GLM 5.3 Flash) took 7.9 s/row with a network in between.

## What this adds to the submission

The 12 Dec head-to-head already had nine hosted models on the 299-case benchmark
(`results/headtohead_summary.md`). The 18 Dec refresh extends the comparison to the
harder, out-of-distribution real-judgment set and uses models that were not available
in December: PARISIMA 4B still ties the frontier on verdict while giving the
law-practice-relevant lower-risk answer.

Every answer, account by account:
- [`answers_deepseek-v41-flash.json`](real_judgments/answers_deepseek-v41-flash.json) &nbsp;|&nbsp; [`score_deepseek-v41-flash.json`](real_judgments/score_deepseek-v41-flash.json)
- [`answers_glm-53-flash.json`](real_judgments/answers_glm-53-flash.json) &nbsp;|&nbsp; [`score_glm-53-flash.json`](real_judgments/score_glm-53-flash.json)
- [`answers_gemma-4-26b-a4b.json`](real_judgments/answers_gemma-4-26b-a4b.json) &nbsp;|&nbsp; [`score_gemma-4-26b-a4b.json`](real_judgments/score_gemma-4-26b-a4b.json)

Raw API responses (with latency per row) in `results/refresh/`.
