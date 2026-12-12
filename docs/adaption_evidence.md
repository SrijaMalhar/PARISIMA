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
