# Does a bigger model read case files better?

Launched 12 Dec 2026 on Adaption AutoScientist, and **not a clean size ablation**: the runs were launched as the
verified data grew, so they do not all train on the same rows. Taken from the API by `eval/autoscientist_runs.py`
([`results/autoscientist_runs.md`](../results/autoscientist_runs.md), which is written from Adaption and cannot drift):
gpt-oss 120B (`e5dcc7b8`) trained on `indian_civil_case_extraction`, 1,390 rows, answers as uploaded; Qwen3.5-2B
(`a8879d9d`) and Gemma-3-4B (`4934ac9a`) on `indian_civil_dispute_extraction`, 1,927 rows, answers as uploaded; and
Qwen3-4B-Base (`f624a128`) on those same 1,927 rows but with Adaption's **Adaptive Data rewrites** as the answers. The
released 4B readers trained on 1,390 and 1,927 rows respectively, both as uploaded. So the table below compares base
models under recipes AutoScientist chose for each, not one variable at a time, and the 53.8% on Qwen3-4B-Base in
particular carries the rewrite ablation with it. It is reported that way rather than tidied up.

| Base model | Size | Recipe AutoScientist chose | Outcome (final, 16 Dec) |
|---|---|---|---|
| Qwen3.5 2B | 2B | LoRA r 16, 3 epochs | **trained** (`a8879d9d`); exported to the `qwen3.5-2b` branch of the model repo |
| Qwen3.5 4B (the PARISIMA readers) | 4B | LoRA r 64 for the 1,390 rows, r 32 for the 1,927 | **trained and released**: 94.3% and 99.7% exact last day |
| Qwen3-4B-Base | 4B | LoRA r 32, 4 epochs | **trained** (`f624a128`), to separate the newer base model from the training data |
| Gemma-3-4B | 4B | LoRA r 32, 4 epochs | **trained** (`4934ac9a`), another model family at the same size |
| gpt-oss 20B | 20B | LoRA r 4, 1 epoch | never produced a model; dropped |
| Llama 3.3 70B Instruct | 70B | LoRA r 64, 5 epochs | never produced a model; dropped |
| gpt-oss 120B | 120B | LoRA r 4, alpha 8, 1 epoch, lr 5e-5, q/v projections only | **trained** (`e5dcc7b8`): `adaption_gpt_oss_120b_indian_civil_case_extrac_e5dcc7b8` |
| Qwen3.5 9B | 9B | LoRA r 32, alpha 64, 3 epochs, lr 1.5e-4, all 7 target modules | **trained** (`efebd2fa`, 18 Dec) on the same 1,927 verified rows as the released 4B reader. 85.16% judged on held-out rows (below the 89.1% of the Adaptive Data ablation at 4B, well above the released 4B's 65.9%). Released as a size-study adapter at [`Srija9632/parisima-9b-adapter`](https://huggingface.co/Srija9632/parisima-9b-adapter); not scored on the 299-case benchmark before submission. |
| Mixtral 8x7B Instruct (MoE) | 46.7B total, 12.9B active | LoRA r 16, alpha 32, 3 epochs, lr 5e-5, k/q/v/o only | **trained** (`3263192a`, 19 Dec) on the same 1,927 verified rows. 73.35% judged on held-out rows — **below the 9B dense run at 85.16% and below Qwen3.5-2B at 86.5%**. On this task the Mixture-of-Experts architecture with 12.9 B active parameters does not beat a dense 9B or 2B model trained on the same data; raw active-parameter count is not what carries the result. Reported as another honest size-study row. |

Eight runs produced a model; the 20B and 70B never did, and are reported as dropped rather than pending. The 120B adapter and the Mixtral 8x7B adapter (46.7 B base) cannot be scored on the free hardware used for every other number here, which is itself the point of the study: the 4B reader is the one a lawyer can run offline. The other runs did finish, and what each produced is in the Outcome column above; what none of them has is a benchmark score, for the reason given under "The question it answers".

## The question it answers

If the 4B reader matches the 70B and 120B models on the exact-last-day score, a lawyer can run PARISIMA on a laptop without sending a client's account to a cloud model. If the larger models are clearly better, the gap is reported here as it is.

Each adapter would be scored with the same head-to-head notebook (`eval/parisima_headtohead_kaggle.ipynb`): exact last
day, article accuracy and dangerous errors, all after the grounding guard. **Only the 4B row was scored that way.** The
free GPU hours went to the released reader instead: the 299-case head-to-head against 9 hosted models, PARISIMA-Bench
Hard, the 23 real-judgment accounts, the metamorphic and distractor splits, and the 4-bit CPU build. What the other
five trained adapters have is Adaption's own judged win rate on that dataset's held-out rows, in
[`results/autoscientist_runs.md`](../results/autoscientist_runs.md): 2B 86.5%, Gemma-3-4B 100.0%, Qwen3-4B-Base 53.8%,
gpt-oss 120B 44.8%. That judge is not the benchmark: it compares the trained model with the base model on held-out rows
of the same training distribution, so a 100% judged win rate is not a last day a lawyer can file on, and the 44.8% on
the 120B is not evidence that a 120B model reads worse. Neither number belongs next to the 99.7%, and they are kept
apart here for that reason.

## Ten languages

The same verified 1,390 rows were also translated by Adaption's Expand job into Gujarati, Punjabi and Urdu (4,163 new rows, 42 credits). A translation changes the words of the account, not the facts, so each translated row keeps its verified case file. The grounding guard now reads dates and High Court names in all three new scripts; every translated row will be checked by the guard before it is used. The 10-language reader trained on those rows
(`6e8a386b`, 13,475 rows, judged 75.1%) was **not released and never scored on the benchmark**, so no number anywhere
in this repository rests on a translated row: every published result is on the seven languages of PARISIMA-Bench.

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

- **Win rate, ties as half** (in the model cards): (wins + ties/2) / n. For the released reader: 59 wins, 13 losses, 52 ties on 124 held-out rows = **68.5%**.
- **Base → adapted** (on the AutoScientist results page): the share of rows where the judge preferred the base, against the share where the adapted model won or tied. Same 124 rows: 13/124 = **11%** against (59 + 52)/124 = **89%**.

Both come from one Gemini-judged comparison on the dataset's own held-out rows. Neither is legal accuracy: the exact last day on PARISIMA-Bench, scored by the Reckoner, is the number that decides which reader is released.

## Results as they arrive

| Run | Base model | Data | Judged win rate | Scored on PARISIMA-Bench? |
|---|---|---|---|---|
| `18f71f8a`, the first released reader | Qwen3.5 4B, r 64 | verified 1,390 rows | 68.5% | Yes: 94.3% exact last day |
| `743ff8f8`, the recommended reader | Qwen3.5 4B, r 32 | verified 1,927 rows | 65.9% | Yes: 99.7% exact last day |
| `6e8a386b`, 10-language | Qwen3.5 4B, r 64 | 13,475 rows: the verified 1,927 rows plus their translations into Hindi, Bengali, Tamil, Gujarati, Punjabi and Urdu (Adaption shows this run as 25 before training against 75 after) | 75.1% | No, and not released: a translated row teaches the same facts in other words, so this was an experiment in coverage, not accuracy |
| `a8879d9d` | Qwen3.5 **2B**, r 16 | verified 1,927 rows | 86.5% | Export on the `qwen3.5-2b` branch of the model repo |
| `f624a128` | Qwen3-4B-**Base**, r 32 | verified 1,927 rows | 53.8% | No: the previous generation at the same size, trained to see how much of the gain comes from the newer base |
| `4934ac9a` | **Gemma-3-4B**, r 32 | verified 1,927 rows | 100.0% | No. A perfect judged win rate on another model family is the clearest sign that this judge measures preference, not law |
| `e5dcc7b8` | **120B** (gpt-oss), r 4 | verified 1,390 rows | 44.8% | No: scoring it needs hardware beyond the free tier, and the judge scored it below its own base |

The win rate is Adaption's own judge on each dataset's held-out rows, with ties as half. Every one of these finished; none is pending. The full list, written straight from the Adaption API, is [`results/autoscientist_runs.md`](../results/autoscientist_runs.md).

Adaption's win rate is a judge's preference, not the exact last day; earlier runs showed the two can disagree (the Adaptive Data rewrites scored higher with the judge while changing the legal article in 34% of rows). The exact-last-day score from the head-to-head notebook decides which reader is released.
