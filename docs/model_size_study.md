# Does a bigger model read case files better?

Launched 12 Dec 2026 on Adaption AutoScientist. Every run uses the same verified data (`indian_civil_case_extraction`, 1,390 rows, original completions, no augmentation), so the only thing that changes is the base model.

| Base model | Size | Recipe AutoScientist proposed | Status at 02:00 IST, 13 Dec |
|---|---|---|---|
| Qwen3.5 2B | 2B | LoRA r16, 3 epochs | no trained model listed yet |
| Qwen3.5 4B (PARISIMA reader) | 4B | LoRA r64, alpha 128 | done, released |
| gpt-oss 20B | 20B | LoRA r4, 1 epoch | no trained model listed yet |
| Llama 3.3 70B Instruct | 70B | LoRA r64, 5 epochs | no trained model listed yet |
| gpt-oss 120B | 120B | LoRA r4, alpha 8, 1 epoch, lr 5e-5, q/v projections only | **done**: `adaption_gpt_oss_120b_indian_civil_case_extrac_e5dcc7b8` (finetune job 3aff2d66) |

Only the 4B and 120B runs have produced a model so far. The 120B adapter cannot be scored on the free hardware used for every other number here (a 120B model does not fit a Kaggle T4 or a laptop), which is itself the point of the study: the 4B reader is the one a lawyer can run offline. If the other runs finish before the deadline they are added here; if they do not, this table says so rather than implying a result.

## The question it answers

If the 4B reader matches the 70B and 120B models on the exact-last-day score, a lawyer can run PARISIMA on a laptop without sending a client's account to a cloud model. If the larger models are clearly better, the gap is reported here as it is.

Each adapter will be scored with the same head-to-head notebook (`eval/parisima_headtohead_kaggle.ipynb`): exact last day, article accuracy and dangerous errors, all after the grounding guard. Results go in the table above when the runs finish.

## Ten languages

The same verified 1,390 rows were also translated by Adaption's Expand job into Gujarati, Punjabi and Urdu (4,163 new rows, 42 credits). A translation changes the words of the account, not the facts, so each translated row keeps its verified case file. The grounding guard now reads dates and High Court names in all three new scripts; every translated row will be checked by the guard before it is used.

## A finding from Visualize

Asked to break down `parisima_invent_scale_a` (5,000 invented rows) by Schedule article, Visualize reported Article 19 in about 35% of rows and inconsistent trigger events in about 64% of the Article 55 rows. This is why PARISIMA trains on verified rows and checks every invented row with the Reckoner rather than trusting generated labels.

## Where the referral credits went (12 to 13 Dec 2026, 8,750 credited in all, from 33 friends' sign-ups and the sign-up grant)

| Job | Adaption feature | Rows | Credits |
|---|---|---|---|
| 11 Dec, before the multilingual work: `parisima_casefiles_pilot` | Invent (spec v1) | 250 | 25 |
| `parisima_casefiles_v2` | Invent (spec v2) | 2,000 | 200 |
| `parisima_invent_scale_a` | Invent (spec v2) | 5,000 | 500 |
| `parisima_invent_scale_b` | Invent (spec v2) | 3,000 | 300 |
| `parisima_invent_scale_c` | Invent (spec v2) | 1,330 | 133 |
| 11 Dec: hosted inference (the story writer and the 9-model baseline) and the first two Adaptive Data runs. The app shows no per-job charge for these, so this line is the remainder: credited minus every itemized job minus the balance | Inference, Adaptive Data | | 92 |
| Verified 1,390 rows into Gujarati, Punjabi, Urdu | Expand: Translate | +4,163 | 42 |
| Verified 1,927 rows into Hindi, Bengali, Tamil, Gujarati, Punjabi, Urdu | Expand: Translate | +11,548 | 116 |
| Verified 1,390 rows into Hindi, Bengali, Marathi, Tamil, Telugu | Expand: Translate | +6,920 | 70 |
| `parisima_indic_native_a`: accounts written natively in 10 languages and code-mixed speech | Invent (spec v3) | 5,000 | 500 |
| `parisima_indic_hard_b`: clock-pausing events and dates near a boundary | Invent (spec v3, hard mix) | 5,000 | 500 |
| `parisima_indic_appeals_c`: 116(a) vs 116(b), ex parte decrees, certified copies | Invent (spec v3, appeals) | 2,720 | 272 |
| 2B, 20B, 70B and 120B training runs | AutoScientist | | 0 (voucher) |
| Preference pairs with Blueprint, reasoning traces, hallucination mitigation and checklist verification on the verified set | Adaptive Data | 1,326 | 14 |
| `parisima_indic_ask_d`: vague and missing dates, answer null and ask | Invent (spec v3) | 5,000 | 500 |
| `parisima_indic_documents_e`: WhatsApp exports, notices, emails, intake forms with distractor dates | Invent (spec v3) | 4,850 | 485 |
| 10-language 4B (Qwen3.5 4B, r64, alpha 128) on the 13,475 translated rows | AutoScientist | | 0 (voucher) |
| Self-improving stack `stack/deepseek-v4-flash-1` | Deploy | | per token |
| PARISIMA-Bench (299 checked cases) translated into Gujarati, Punjabi and Urdu, so the benchmark covers all 10 languages | Expand: Translate | +897 | 12 |
| `parisima_indic_preference_p`: correct vs one-dangerous-mistake case files | Invent (preference pairs) | 4,890 | 489 |
| `parisima_indic_ml_or_as_m`: accounts written natively in Malayalam, Odia and Assamese (languages 11 to 13) | Invent (spec v3) | 2,500 | 250 |
| `parisima_scheduled22_a`: the other ten scheduled languages (Bodo, Dogri, Kashmiri, Konkani, Maithili, Manipuri, Nepali, Sanskrit, Santali, Sindhi), so all 22 languages of the Eighth Schedule are covered | Invent (spec v3) | 5,000 | 500 |
| `parisima_scheduled22_hard_b`: hard cases (appeals, vague dates, restarts, near-boundary) in the same ten languages | Invent (spec v3, hard mix) | 5,000 | 500 |
| `parisima_scheduled_preference_p2`: preference pairs in the scheduled languages | Invent (preference pairs) | 2,000 | 200 |
| Metamorphic (date-shifted) PARISIMA-Bench translated into Gujarati, Punjabi and Urdu | Expand: Translate | +897 | 12 |
| `parisima_scheduled_ask_d13`: ask-don't-guess in Malayalam, Odia, Assamese and the ten other scheduled languages | Invent (spec v3) | 5,000 | 500 |
| `parisima_scheduled_documents_e13`: real-world documents with distractor dates in the same thirteen languages | Invent (spec v3) | 5,000 | 500 |
| Limitation Act, 1963 PDF read into 38 sections (Forge) | Improve Data Quality: File | 38 sections | 38 |
| `indian_limitation_act_qa`: statute-grounded questions and answers from the Act's own text, with a Blueprint (cite the section or article, state periods exactly, say when the text does not answer), reasoning traces, hallucination mitigation and checklist verification | Adaptive Data on the PDF, Expand | 38 → 20,000 | 202 |
| Verified 1,390 rows: more examples of the same task, related legal tasks, and other-domain data so the reader keeps its general skills | Expand | 1,390 → 19,999 | 189 |

Invent labels were audited after six sets (`results/invented_label_audit.md`): only 34% of the appeals set passes the checker and the other five pass 0%. From that point no credit went to new Invent jobs; the rest went to Expand on verified rows and to Forge on the Act itself. Balance at 00:40 IST on 13 Dec: 1,609 credits. Itemized jobs plus that balance account for all 8,750 credits (7,141 spent). The balance is kept for checklist verification of the finished sets and for new sign-ups.

Translated rows keep their verified case files. Every invented row is screened by `tools/verify_invented.py` (schema, article and trigger, event rules, the grounding guard and the Reckoner) before it is used; the share kept is reported per job and per script.

## Two ways Adaption reports a win rate

Adaption shows the same judged comparison in two forms, and this project quotes both, so they are spelled out here.

- **Win rate, ties as half** (in the model cards): (wins + ties/2) / n. For the released reader: 59 wins, 13 losses, 52 ties on 124 held-out rows = **68.6%**.
- **Base → adapted** (on the AutoScientist results page): the share of rows where the judge preferred the base, against the share where the adapted model won or tied. Same 124 rows: 13/124 = **11%** against (59 + 52)/124 = **89%**.

Both come from one Gemini-judged comparison on the dataset's own held-out rows. Neither is legal accuracy: the exact last day on PARISIMA-Bench, scored by the Reckoner, is the number that decides which reader is released.

## Results as they arrive

| Run | Data | Adaption win rate on the dataset (base → adapted) | Legal domain win rate |
|---|---|---|---|
| Qwen3.5 4B, r64 (`18f71f8a`, the released PARISIMA reader) | verified 1,390 rows | 11 → 89 | 40 → 70 |
| Qwen3.5 4B, r64 (`6e8a386b`, 10-language) | 13,475 rows: the verified 1,927 rows plus their translations into Hindi, Bengali, Tamil, Gujarati, Punjabi and Urdu | 25 → 75 | 40 → 70 |
| 120B (`e5dcc7b8`) | verified 1,390 rows | trained; scoring needs hardware beyond the free tier | |
| 2B, 20B, 70B | verified 1,390 rows | no trained model listed at 02:00 IST, 13 Dec | |

Adaption's win rate is a judge's preference, not the exact last day; earlier runs showed the two can disagree (the Adaptive Data rewrites scored higher with the judge while changing the legal article in 34% of rows). The exact-last-day score from the head-to-head notebook decides which reader is released.
