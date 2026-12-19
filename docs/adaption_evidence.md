# Every Adaption feature PARISIMA used, with the id to look it up

A review of the public repo marked Forge, Blueprint, preference pairs and the self-improving stack as "not used". They were used; the evidence was spread across several files. This page puts it in one place. Ids are Adaption dataset, job or stack ids in organisation `d5f85a49-4ff2-4685-bc45-43bee8037b63`; statuses as read from the Adaption API at 02:00 IST, 13 Dec 2026.

| Feature | What PARISIMA did with it | Id | Status | Result and where |
|---|---|---|---|---|
| **Forge** (raw document to training data) | Uploaded the Limitation Act, 1963 PDF; Forge read it into 38 sections (text, section headers, tables) | `a348cf03-a67f-464e-a3d2-6ca6d467aad6` | preprocessed, 38 rows | `docs/model_size_study.md` |
| **Blueprint** (policy rules) | On the Act: every answer cites the section or Schedule article, states periods exactly, says when the text does not answer, never says in time or late without dates, says s.5 condonation never applies to suits, max 150 words. Adaption turned it into a rule set ("Identity / Response logic / Constraints") | same job, `indian_limitation_act_qa` | running, 38 → 20,000 rows | `docs/blueprint_policy.md` |
| **Blueprint** on the verified set | Preference pairs with Blueprint, reasoning traces, hallucination mitigation, checklist verification | `9f5ee6da` (`indian_limitation_extraction`) | launching since 12 Dec | `docs/blueprint_policy.md` |
| **Preference pairs** (Invent) | Correct case file vs one dangerous mistake (the 116(a)/(b) slip, a missed restart), 7 and 13 languages | `1c69060c` (`parisima_indic_preference_p`), `69ad6938` (`..._p2`) | launching since 12 Dec | `docs/invent_spec_v3_variants.md` |
| **Self-improving inference stack** | `stack/deepseek-v4-flash-1`, deployed and live; first test returned the correct Article 116(a) for a High Court appeal | stack `df7308ab-87c4-4569-95eb-3b3de0b7d26f` | live, 1,073 tokens | `docs/adaption_stack.md` |
| **Expand: Translate** | Verified rows into 8 Indian languages (22,631 new rows) and the benchmark into Gujarati, Punjabi, Urdu | `6efb6157`, `3933e622`, `d4caa83f`, `0d22a635`, `86a003fc` | done | `results/data_quality_checks.md`, `results/bench10_translation_check.md` |
| **Expand** (same task, related tasks, other domains) | The verified 1,390 rows grown to 19,999 | `cc49b88f` | expanding | `docs/model_size_study.md` |
| **Invent** | 7 multilingual sets in all 22 scheduled languages, each audited row by row against the Reckoner's rules | `8c097a55`, `c3ed82fb`, `3c4ae389`, `21e9edce`, `1c49f100`, `91af5f87`, `7e2af5d8` | done | `results/invented_label_audit.md` (34% pass in one set, 0% in six) |
| **Adaptive Data** | Rewrites of the 1,390-row set, then an AutoScientist ablation on them | `85a917ca` (adapted version), ablation `164eb88e` | done | `results/visualize_findings.md`, `model_cards/model_card_ablation.md` |
| **Visualize** | Found the rewrites changed or erased the legal article in 473 of 1,390 rows (34%) | on `85a917ca` | done | `results/visualize_findings.md` |
| **AutoScientist** | The released 4B reader, the 1,927-row reader, a 10-language reader, the ablation, and a 2B to 120B size study | `18f71f8a`, `6e8a386b`, `164eb88e`, `e5dcc7b8` (120B) | 4B runs and 120B done | `docs/model_size_study.md` |
| **Export** | Both 4B readers to Hugging Face and Kaggle | | done | README, Released openly |

## What is still waiting on Adaption

Six jobs launched on 12 Dec between 20:39 and 21:25 IST have shown `launching` for more than five hours: `42c5e0dc`, `2361b03a`, `69ad6938`, `1c69060c`, `f4992135`, `9f5ee6da`. Their credits are already counted in the ledger. If they finish, their rows go through the same checker before any use.

## What was added 18-19 Dec

Four more pieces, all on the Adaption platform, run the night before and day of the deadline:

| Feature | What PARISIMA did with it | Id | Status | Result and where |
|---|---|---|---|---|
| **AutoScientist** size-study at 9B (dense) | `Qwen/Qwen3.5-9B` on the same 1,927 verified rows as the released 4B reader, so the only variable is model size. Adapter released on Hugging Face. | `efebd2fa-f11c-46d9-9a53-34fe9094efad` | succeeded, 18 Dec | 85.16% judged; `docs/model_size_study.md`, [`Srija9632/parisima-9b-adapter`](https://huggingface.co/Srija9632/parisima-9b-adapter) |
| **AutoScientist** size-study at MoE | `mistralai/Mixtral-8x7B-Instruct-v0.1` (46.7B total / 12.9B active) on the same 1,927 verified rows. Tests whether sparse MoE at this scale beats a dense 9B on this task — it does not. | `3263192a-6510-4b50-a33c-3e4038a3c1a4` | succeeded, 19 Dec | 73.35% judged; `docs/model_size_study.md`, adapter staged |
| **`/responses` endpoint** on three Adaption-hosted frontier models | Re-ran the 23 real-judgment accounts on `deepseek-v4.1-flash-1017`, `glm-5.3-flash`, and `gemma-4-26b-a4b-it` to close the gap between the 12 Dec baseline (nine hosted models, since partially deprecated) and what was live on the deadline. | n/a (hosted) | done, 18 Dec | PARISIMA 4B ties the strongest hosted model on verdict (8/23 both), beats the two smaller 8-to-2 and 8-to-1, fewer dangerous deadlines than DeepSeek (2 vs 3). `results/hosted_refresh.md` |
| Comparison chart | Used Adaption `/responses` with the `code_execution` tool to prototype a 4-model comparison chart, then rendered the final committed PNG locally with matplotlib from the same numbers so the chart's provenance is a plain Python script in the repo. Not an output of Adaption's dedicated Visualize feature. | `assets/src/parisima_vs_hosted_chart.py` | done, 18 Dec | `assets/demo/parisima_vs_hosted.png` (in README), `results/hosted_refresh.md` |

All four use the same organisation and the same API key as the earlier work; every id above can be verified with `GET /api/v1/autoscientist/{id}` or the dashboard. The 18-19 Dec work extends the earlier Adaption usage (AutoScientist and `/responses`) with two more trained adapters and three more hosted-model baselines on the real-judgment set, all reproducible with one script each.
