# The deadline envelope, measured

`envelope.py` writes out every last day the Act allows on the same facts, by taking away, one at a time and in every combination, the benefits the Act makes conditional on a legal test a client's account cannot settle (ss. 18, 19, 14, 12(2), 6, and which court an appeal lies to under Article 116). Only readings that still pass the grounding guard against the client's own words are kept. Produced by `python eval/envelope_eval.py`; no model and no network.

The reader's answers used here are the saved ones in `results/candidates/answers_parisima-1927_bench299.json`. On that
run the grounding guard lets 259 deadlines through; on the separate head-to-head run (`results/headtohead_results.json`)
it let 258 through. Same weights, two runs, one case apart, both right on every deadline they gave.

## 1. How much of a deadline is conditional

On the 261 held-out cases that have a decided gold answer, built from case files that are right by construction:

- **68 of 261** rest on at least one benefit the other side can contest.
- In **19** of those the outcome itself changes: in time under one admissible reading, late under another. The arithmetic is not what decides the case; the legal condition is.
- Median gap between the earliest and latest admissible last day, where there is one: **237.0 days** (largest 4353).

## 2. Working to the earliest admissible day

A deadline is dangerous when it gives a client more time than the law does. The point answer is the reader's own reading; the conservative answer is the earliest last day any admissible reading allows.

| System | Deadlines | Dangerous, point answer | Dangerous, conservative | Gold last day inside the envelope |
|---|---|---|---|---|
| PARISIMA 4B (released, full precision) | 259 | 0 | **0** | 259 of 259 |
| PARISIMA 4B, 4-bit on a CPU | 245 | 0 | **0** | 245 of 245 |
| Qwen3.5-4B base, told the rules | 99 | 2 | **2** | 96 of 99 |
| hosted: deepseek-v4-flash | 152 | 0 | **0** | 151 of 152 |
| hosted: gemma-4-26b-a4b-it | 1 | 0 | **0** | 1 of 1 |
| hosted: gemma-4-31b-it | 40 | 0 | **0** | 40 of 40 |
| hosted: glm-5.2 | 66 | 2 | **2** | 64 of 66 |
| hosted: glm-5.3-flash | 89 | 0 | **0** | 89 of 89 |
| hosted: nemotron-SEA-LION-v4.8-120b-a12b | 30 | 1 | **1** | 29 of 30 |
| hosted: qwen-SEA-LION-v5-397b-a17b-plus | 85 | 0 | **0** | 85 of 85 |
| hosted: qwen3.5-397b | 126 | 0 | **0** | 125 of 126 |
| hosted: qwen3.8-27b | 7 | 0 | **0** | 7 of 7 |

The grounding guard has already stopped most dangerous deadlines before this point, so across every system above the remaining count falls only from 5 to 5. The envelope is not another filter on the model. What it adds is the column below.

## 3. The warning no other number carries

A **silent risk** is a case where the deadline given is a date in the future, so the lawyer is told there is still time, while another reading of the client's own facts, equally admissible under the Act, says the claim is already barred. Nothing in the answer shows it. The envelope names it, and names the condition it turns on.

| System | Deadlines | Contested | Outcome contested | **Silent risks** |
|---|---|---|---|---|
| PARISIMA 4B (released, full precision) | 259 | 67 | 18 | **18** |
| PARISIMA 4B, 4-bit on a CPU | 245 | 59 | 15 | **15** |
| Qwen3.5-4B base, told the rules | 99 | 42 | 12 | **12** |
| hosted: deepseek-v4-flash | 152 | 35 | 9 | **9** |
| hosted: gemma-4-26b-a4b-it | 1 | 1 | 0 | **0** |
| hosted: gemma-4-31b-it | 40 | 13 | 4 | **4** |
| hosted: glm-5.2 | 66 | 14 | 5 | **5** |
| hosted: glm-5.3-flash | 89 | 20 | 4 | **4** |
| hosted: nemotron-SEA-LION-v4.8-120b-a12b | 30 | 8 | 2 | **2** |
| hosted: qwen-SEA-LION-v5-397b-a17b-plus | 85 | 21 | 3 | **3** |
| hosted: qwen3.5-397b | 126 | 28 | 5 | **5** |
| hosted: qwen3.8-27b | 7 | 2 | 0 | **0** |

The released reader's 18 are listed in `results/envelope.json`. The first three:

| Case | Deadline the lawyer is given | Earliest admissible last day | Then the claim is |
|---|---|---|---|
| pj00012 | 2022-07-22 (in_time) | 2022-05-30 (53 days earlier) | late |
| pj00033 | 2028-12-06 (in_time) | 2025-12-13 (1089 days earlier) | late |
| pj00123 | 2026-02-18 (open) | 2025-12-19 (61 days earlier) | expired |

## 4. What it costs

| System | Right answers untouched | Right answers moved earlier | Median days given up where it moved |
|---|---|---|---|
| PARISIMA 4B (released, full precision) | 203 of 259 | 56 | 342.5 |
| PARISIMA 4B, 4-bit on a CPU | 197 of 245 | 48 | 398.0 |
| Qwen3.5-4B base, told the rules | 66 of 96 | 30 | 448.5 |
| hosted: deepseek-v4-flash | 122 of 151 | 29 | 435 |
| hosted: gemma-4-26b-a4b-it | 0 of 1 | 1 | 435 |
| hosted: gemma-4-31b-it | 30 of 40 | 10 | 132.5 |
| hosted: glm-5.2 | 52 of 64 | 12 | 132.5 |
| hosted: glm-5.3-flash | 74 of 89 | 15 | 341 |
| hosted: nemotron-SEA-LION-v4.8-120b-a12b | 24 of 29 | 5 | 435 |
| hosted: qwen-SEA-LION-v5-397b-a17b-plus | 70 of 85 | 15 | 537 |
| hosted: qwen3.5-397b | 103 of 125 | 22 | 441.5 |
| hosted: qwen3.8-27b | 6 of 7 | 1 | 14 |

A case with no contested benefit is untouched: the conservative day is the point answer, and the point answer is what PARISIMA still gives. The envelope never replaces it. The cost falls only on cases that lean on a condition the other side can attack, which is exactly where a lawyer wants to be warned.

## 5. On the 23 accounts written from real judgments

These are the hardest accounts PARISIMA has, written from real Supreme Court and Delhi judgments, and the released reader's weakest result. It decides 10 of them after the guard. The court's own last day lies inside the envelope in **6 of 10**, and the court's verdict is among the admissible readings in **7 of 10**.

The reader's own answer gives the gold last day in 4 of 10. The earliest admissible reading gives it in **5 of 10**. It recovers R20, R21, where the reader leaned on a restart the facts do not establish: in Micrographics it treated a 1999 letter as a signed acknowledgment under s.18, and in Anil Duggal a 2003 payment as recorded in the payer's own writing under s.19. Withdraw each and the last day is the gold one. It loses R18, where the same withdrawal moves a correct date 25 days early; the verdict there is late either way. These are 10 cases, so 4 against 5 is a direction, not a result.

| Case | Court | Court's last day | Reader's answer | Earliest | Latest | Readings agree on |
|---|---|---|---|---|---|---|
| R05 Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | 2017-08-04 | 2025-02-28 | 2025-02-28 | 2025-02-28 | open |
| R06 Usha Devi v. Ram Kumar Singh | late | 1993-01-16 | 1993-01-16 | 1993-01-16 | 1993-01-16 | late |
| R16 M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | 2023-10-30 | 2016-09-12 | 2016-09-12 | 2016-09-12 | late |
| R17 Satish Kumar v. Reena Bhoumik | in_time | 2007-11-15 | 2007-11-15 | 2007-11-15 | 2007-11-15 | in_time |
| R18 Harcharan Singh v. Sunil Sarin | late | 1999-01-04 | 1999-01-04 | 1998-12-10 | 1999-01-04 | late |
| R19 Jagat Ram v. Varinder Prakash | late | 1979-09-05 | 1944-09-18 | 1944-09-18 | 1944-09-18 | late |
| R20 Micrographics India v. Govt. of NCT of Delhi | late | 2000-06-26 | 2002-01-22 | 2000-06-26 ✓ | 2002-01-22 | late |
| R21 Anil Duggal v. National Building Construction Corporation Ltd. | late | 2006-06-13 | 2006-06-19 | 2006-06-13 ✓ | 2006-06-19 | late |
| R22 Ashok Kumar v. Kartar Singh | in_time | 2016-12-02 | 2014-02-24 | 2014-02-24 | 2014-02-24 | late |
| R26 Babu Lal v. Kishan Lal | late | 2006-06-21 | 2006-06-21 | 2006-06-21 | 2006-06-21 | late |

## 6. Real courts decide these conditions both ways

The premise is not a hypothesis. In **7 of the 26 real judgments** in `data/real_cases_v1.json` the parties fought over whether one of these very conditions was met, and the courts **allowed** the benefit in 3 and **refused** it in 4. A system that reports one last day is quietly betting on how that question will be answered.

| Case | Court | The condition in issue | Held | Envelope on the court's own facts |
|---|---|---|---|---|
| R07 Rajinder Valecha v. Satpal | Delhi High Court, 2018 | s.19: a cash payment with nothing in writing | **refused**: the court counted from the last signed receipt, not the later cash payment | 2012-02-25 either way (late) |
| R08 Greatech Fashions v. S.K. Industries | Delhi High Court, 2025 | s.19: a part payment | **allowed**: the court counted from the last part payment | 2023-09-06 to 2024-07-19 (late) |
| R09 Raj Kumar Tiwari HUF v. Satya Prakash Kansal | Delhi High Court, 2025 | s.18: was there a written acknowledgment at all? | **refused**: no written acknowledgment | 2019-11-18 either way (late) |
| R18 Harcharan Singh v. Sunil Sarin | High Court of Delhi, 2013 | s.19: an interest payment by cheque | **allowed**: barred even giving the interest payment the benefit of Section 19 | 1998-12-10 to 1999-01-04 (late) |
| R20 Micrographics India v. Govt. of NCT of Delhi | High Court of Delhi, 2018 | s.18: is a letter limiting payment an acknowledgment? | **refused**: the 1999 letter denies liability and is not an acknowledgment | 2000-06-26 either way (late) |
| R22 Ashok Kumar v. Kartar Singh | High Court of Delhi, 2017 | s.18: is a dishonoured cheque an acknowledgment? | **allowed**: the cheque is an acknowledgment under s.18; suit within time | 2014-02-24 to 2016-12-02 (in_time, late) |
| R26 Babu Lal v. Kishan Lal | High Court of Delhi, 2010 | s.12(2): time to get the certified copy | **refused**: no s.12(2) benefit because the copy was applied for after the period expired | 2006-06-21 either way (late) |

Two of them carry the point on their own.

**Ashok Kumar v. Kartar Singh** (Delhi High Court, 2017) turned on whether a dishonoured cheque was an acknowledgment under s.18. On the court's own facts the envelope is 24.02.2014 to 02.12.2016 and the readings disagree: **late** on one, **in time** on the other. That is exactly the question the court decided, and it decided it in the client's favour. A tool that prints 02.12.2016 and nothing else has bet on the outcome of the contested issue without saying so.

**Micrographics India v. Govt. of NCT of Delhi** (Delhi High Court, 2018) went the other way: the court held that a letter limiting payment denies liability and is not an acknowledgment. The conservative reading is the court's, and it is the gold last day, 26.06.2000, which the released reader missed by treating the letter as a signed acknowledgment.
