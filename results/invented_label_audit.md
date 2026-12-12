# Can Adaption Invent's labels be trusted? Audit of the multilingual invented sets

Seven multilingual Invent jobs (spec v3: a fixed list of 16 Schedule articles, the trigger each article allows, and a fixed list of event types) were sampled through the Adaption viewer (first 100 rows each) and every row was run through the same checks as `tools/verify_invented.py`: JSON shape (V1), article and proceeding (V2), trigger allowed for the article and known event types (V3), event rules (V4), every date written in the account and the High Court rule for 116(a)/(b) (V5).

| Invented set | Rows passing every check | Most common failure |
|---|---|---|
| `parisima_indic_appeals_c` (116(a)/(b), 123, 137) | **34 / 100** | trigger not allowed for the article (21), a date not in the account (17), 116(a) with no High Court named (12) |
| `parisima_indic_native_a` (10 languages, balanced) | 0 / 100 | trigger not allowed for the article (73) |
| `parisima_indic_hard_b` (hard cases) | 0 / 100 | trigger not allowed for the article (71) |
| `parisima_indic_documents_e` (documents with distractor dates) | 0 / 100 | trigger not allowed for the article (75) |
| `parisima_indic_ml_or_as_m` (Malayalam, Odia, Assamese) | 0 / 100 | trigger not allowed for the article (78) |
| `parisima_scheduled_documents_e13` (documents in 13 scheduled languages) | 0 / 100 | trigger not allowed for the article (94), event types outside the list (98) |
| `parisima_indic_ask_d` (vague and missing dates) | 0 / 100 | trigger not allowed for the article (77), article not in the Schedule list (23: "116", "136", "58") |

This is not a naming slip. The generated files use free-text triggers ("Lease agreement executed", "loan_disbursed", "decree_passed", "accident") instead of the reader's trigger list, and many articles are wrong for the facts (an arrears-of-rent account labelled Article 54 instead of 52; in the ask-don't-guess set, clock events such as `acknowledgment_signed` and `legal_disability` are put in the trigger slot). The spec named every allowed article and trigger; the generator did not hold to it.

## What PARISIMA does with this

- Invented **labels** are never used for training or evaluation unless a row passes every check. Only the 34% of the appeals set that passes is eligible. After seven sets, no more credits go to Invent labels; the remaining credits went to Expand on the verified rows and to Forge on the Act itself.
- Invented **accounts** (the client narratives in 22 languages) remain useful as unlabelled text: they can be labelled by the reader and kept only where the guard and the Reckoner accept the file and independent readers agree.
- The translated sets are the opposite case: a translation changes the words, not the facts, so each row keeps a verified case file. In the translated benchmark, 100 of 100 sampled rows kept every date (see `bench10_translation_check.md`).

This is the strongest evidence in the project for its central design choice: a model reads, a rule engine decides, and nothing generated is trusted until it is checked.
