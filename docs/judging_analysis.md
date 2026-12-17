# PARISIMA: how the Adaptive Intelligence Challenge is judged, where we stand, and how to win clearly

Checked on 12 December 2026 against the official HackCulture page, the public entries on Hugging Face, and the winners of Adaption's previous challenge. Scores are my estimates, written to be honest rather than kind.

## 1. What is actually judged

The official page lists five evaluation criteria and gives no weights, so treat them as equal (20 points each):

| # | Official criterion | What a judge will look for |
|---|---|---|
| C1 | Measurable performance improvement over baseline | A clear number, base vs adapted, on a held-out test, ideally with confidence intervals |
| C2 | Quality and originality of the adapted training dataset | A dataset they can open, that is correct, original, and documented |
| C3 | Real-world applicability and impact | A real user, a real problem, evidence it works on real cases |
| C4 | Technical implementation and use of Adaptive Data, AutoScientist and Visualize | All three tools used for a reason, not as decoration |
| C5 | Open release quality (model card, documentation, reproducibility) and submission on Kaggle and Hugging Face | Everything public, on both platforms, reproducible by a stranger |

Submission form: idea description, Kaggle link, Hugging Face link, plus optional GitHub, social posts and other URLs. **Once submitted it cannot be changed.** Window closes 17 Dec, 11:59 PM IST. Judging 18 to 19 Dec, top 10 announced with scores on 19 Dec, top 3 on 21 Dec.

The weekly goodies are a separate activity (top credit usage plus a LinkedIn post) and do not affect the final ranking.

## 2. What Adaption's judges rewarded last time

Adaption ran the global AutoScientist Challenge in June to August 2026 with the same tools.

- **1st place, Data & Visualization (Carson Rodrigues, PolyChart).** Trained against an exact, computed label (a signed "lie factor") instead of a yes/no label, ran a controlled study of 176+ fine-tuning jobs, and released datasets, weights, notebooks, a live demo and an open-source client.
- **2nd place, Legal (N Divij).** A legal contract NLI model.

The pattern: **exact, verifiable labels, controlled experiments, and complete public releases.** PARISIMA's core design (every label computed by a deterministic Reckoner) is exactly that pattern, applied to law.

## 3. The field right now

About 60 models tagged `adaption_` were published on Hugging Face since the challenge opened on 19 Nov, plus entries under other names. The strongest:

| Entry | Task | Best evidence | Weak spots |
|---|---|---|---|
| Rohit Madhavan, Readback-Guard | Air-traffic readback errors | Base 90.6% caught with 39.3% false alarms vs 98.6% and 1.8%; Wilson intervals; McNemar p < 1e-33; real ATCO2 set; GGUF; video; Kaggle walkthrough; honest ablation (his Adaptive Data run was worse) | Narrow user group; binary task |
| Srajan Mishra, Signoff-4B | Verilog | ~180k compiler-verified rows; three public benchmarks (Signoff-60 35% to 93.3%, VerilogEval-v2 43.0% to 64.1%, CVDP 0 to 22.9%); decontamination audit; Ollama | Little use of Adaptive Data or Visualize |
| Padmini, Numeric Fact Checker | Check numbers in claims | 12,000 rows from a deterministic generator; three test sets incl. 26 real claims; McNemar; calculator check lifts real-world verdicts to 96.2%; Kaggle model and notebook | Real-world set too small to be significant; no demo |
| Kavach, Agent Shield, others | Safety, scams, agriculture, finance | Mostly a single AutoScientist win rate (e.g. 31% to 39%) or training loss | No held-out exact metric, no baseline comparison |

## 4. Scorecard (my estimate, out of 20 per criterion)

| Criterion | PARISIMA this morning | PARISIMA now | After the plan | Rohit | Srajan | Padmini |
|---|---|---|---|---|---|---|
| C1 Improvement over baseline | 10 | 10 | 18 (if the Kaggle numbers are strong) | 19 | 18 | 17 |
| C2 Dataset quality and originality | 13 | 14 | 19 | 16 | 17 | 16 |
| C3 Real-world applicability | 16 | 18 | 20 | 17 | 15 | 13 |
| C4 Use of Adaption's tools | 15 | 15 | 18 | 17 | 14 | 14 |
| C5 Open release quality | 8 | 9 | 19 | 18 | 17 | 16 |
| **Total** | **62** | **66** | **94** | **87** | **81** | **76** |

"Now" counts what was added on 12 Dec afternoon (grounding guard with measured results, limitation note, metamorphic test, self-consistency abstention). It moves C3 most; C1 and C5 still wait on Kaggle and on publishing.

Why today is lower than the 74 I gave this morning: the official criteria give release quality a full fifth, and checking showed that **neither training dataset is published on Hugging Face or Kaggle, there is no public repo, no public demo, and the head-to-head notebook has not been run.** All of that is fixable in a day, and none of it needs credits.

Honest limit: nobody can promise a one-sided win. The decisive unknown is C1, the Kaggle result. Everything else below is in our control.

## 5. What no other entry has

1. **The answer is computed by law, not guessed by a model.** The Reckoner agrees with 26 of 26 real Supreme Court and Delhi court verdicts (7 of 9 last days where the court stated one; the two misses are explained in the README), holds 12 of 12 legal properties on 4,000 random cases, and its Python and JavaScript versions agree on 3,011 of 3,011 cases.
2. **A head-to-head against 9 large hosted models in 2 modes (18 configurations)** on the same 299 cases, with per-case answers published and significance tests. The best entries compare against 1 or 2 models.
3. **A safety metric, not only accuracy.** "Dangerous errors" (telling a client they have more time than the law gives): 201 when hosted models compute dates themselves, 33 when they only read and the Reckoner computes (down 84%).
4. **The judge-versus-truth ablation.** Adaption's own AutoScientist judge gave the model trained on Adaptive Data rewrites an 89.1% win rate, against 68.5% for the verified data, although Visualize showed those rewrites changed or erased the legal article in 473 of 1,390 rows (34%). The head-to-head notebook now tests both models on exact last days. Either outcome is a finding Adaption will care about.
5. **A grounding guard that stops wrong deadlines before a client sees them.** No model involved: every date in the case file must appear in the client's words (7 scripts), the dates must be in a possible order, the engine must accept the article, and the appeal court must match the account. On all 2,691 reader answers from the 9 hosted models it cut wrong deadlines from 36 to 5 and dangerous ones from 33 to 3, while flagging 0 of the 299 correct case files.
6. **A lawyer-ready limitation note** with what to do next under Sections 3 and 5 (condonation for late appeals and applications, never for suits), checked on every late case in the test set.
7. **A metamorphic test**: the same 299 accounts with every date moved by 400 to 2,400 days and the gold answer recomputed by the engine, so robustness is measured exactly, not guessed.
8. **A live model judges can try.** The real 4B reader runs on a free CPU Space behind the guard and the engine, and the deterministic half handles about 2,600 cases a second on one core (about 6 hours for all ~5 crore pending cases in India).
9. **Offline and private.** A GGUF build that runs on a laptop, so a client's privileged account never leaves the lawyer's machine, with the cost of quantization measured on real cases. The pipeline is already proven end to end on a tiny model of the same architecture.
10. **Seven Indian languages** (English, Hindi, Marathi, Tamil, Telugu, Kannada, Bengali) and a problem with scale: about 5 crore cases are pending in Indian courts, and limitation is the first bar every civil case must clear.

## 6. The plan, in order of points per hour

| # | Action | Criteria | Who | Time | Proof it is done |
|---|---|---|---|---|---|
| 1 | Run `eval/parisima_headtohead_kaggle.ipynb` on Kaggle (T4, Internet on), save with outputs, make public | C1, C5 | Srija | 1 to 2 h of GPU | Public notebook link with the ranked table |
| 2 | Export the ablation model to Kaggle from Adaption (AutoScientist tab, Kaggle, Public), attach it to the notebook before step 1 | C1, C4 | Srija | 10 s plus a few minutes | Notebook prints the ABLATION line |
| 3 | Export both training datasets from Adaption's Share tab to Hugging Face and Kaggle (Public) | C2, C5 | Srija | 5 min | Dataset pages exist; Adaption adds its quality cards |
| 4 | Upload `release/bench/` to Hugging Face and Kaggle as PARISIMA-Bench | C1, C2, C5 | Srija | 10 min | Dataset pages exist |
| 5 | Create a Docker Space from `release/live_space/` (after step 7 uploads the GGUF; before that it runs without the model). It runs the real 4B model on a free CPU: judges can type their own case | C1, C3, C5 | Srija | 10 min plus about 15 min of build | Public live demo link |
| 6 | Push the repo to GitHub | C5 | Srija | 5 min | Repo link |
| 7 | Run `offline/parisima_offline_gguf_kaggle.ipynb`; upload the GGUF bundle | C3, C5 | Srija | 60 to 90 min | GGUF repo and offline results |
| 8 | Fill results into the model cards, README, demo and benchmark card; paste the cards on HF and Kaggle | C1, C5 | Srija | 1 h | Cards show real numbers |
| 9 | Full decontamination audit of all 3,317 training rows once the datasets are public | C2 | Srija | 30 min | Audit table in the README |
| 10 | Write the submission description and a 60 to 90 second demo video script | C3, C5 | Srija | 1 h | Text ready to paste |
| 11 | Submit once, after everything above is public | all | Srija | 10 min | Before 17 Dec, 11:59 PM IST |

## 7. Risks

- **C1 is not yet measured.** If the 4B reader is weaker than the AutoScientist win rate suggests, the story still rests on the Reckoner, the safety metric and the ablation, but C1 drops.
- **T4 GPUs have no bfloat16.** Both notebooks smoke-test float16 and fall back to float32.
- **The page says the challenge is "aimed at working professionals".** It is open globally and does not exclude students, but strong evidence matters even more.
- **Submissions cannot be edited.** Submit once, last, with every link public.

## 8. What went wrong (and what each mistake cost)

| # | What happened | What it cost | Fix |
|---|---|---|---|
| 1 | Credits went to the weekly prize: about 1,250 spent, most on Invent rows that failed quality (Invent ignored the controlled vocabulary; 2,000 Invent rows reached a 1.9% win rate) | Nothing left for Forge, Blueprint and Expand, which the challenge names; C4 has less to show | Tell the story honestly: Invent was measured and rejected with row-level evidence, which is itself a finding |
| 2 | Analysis was built before the headline number: the 4B head-to-head has still not run | C1, the criterion that decides most, is unmeasured 5 days before the deadline | Run the Kaggle notebook first thing |
| 3 | Release was left for last | No dataset, benchmark, demo or repo is public yet; the HF model cards are Adaption's auto-cards | One release day (plan steps 3 to 8) |
| 4 | The notebook was never executed end to end before today | A bug would have crashed the real-cases cell on Kaggle (JSON `null` inside Python code) | Found and fixed by the stand-in run; both notebooks are now smoke-tested end to end |
| 5 | Two numbers were wrong when first stated: the label mix ("67.2%"), and today the guard's first figure ("catches 91.6% of wrong answers") counted answers the engine already rejects | Credibility, if a judge had checked | Both corrected; the guard is now measured on silent errors only, the ones a client would see |
| 6 | The ablation changed two things at once: AutoScientist picked r16 and lr 5e-5 for the rewrites, r64 and lr 2e-4 for the verified data | It is not a clean one-variable test | Disclose it in the card; the exact-metric result still shows which model is safer to use |
| 7 | The test accounts are written by a model from gold facts, and the 8 real accounts were written by us from judgments | Real-world evidence is thinner than it looks; no lawyer has reviewed an output | Ask one practising advocate or law-school teacher to rate 20 limitation notes; even 20 ratings change C3 |
| 8 | English is 129 of the 299 cases; each Indian language has 24 to 40 | Per-language numbers have wide intervals | Report intervals per language; never claim more than they show |
| 9 | The leakage audit covers 200 of the 3,317 training rows (the view API returns at most 100 rows per dataset) | A judge could question train-test separation | Full audit as soon as the datasets are exported |
| 10 | The weekly-prize rule (tokens or credits, and which prize) was never confirmed in writing before spending | Effort may have gone to a prize that is not the one we wanted | The official FAQ says credit usage plus a LinkedIn post; Avi has been asked |

## 9. Ideas not built yet (worth it only after the plan above is done)

- **Voice-note intake, offline.** Clients send voice notes; offline speech recognition in front of the reader would make the whole chain work from a phone recording without internet.
- **Court holiday calendars.** The engine already accepts holidays (Section 4); loading the Supreme Court and High Court calendars would remove assumption A2.
- **Evidence spans.** Training the reader to quote the sentence each date came from would make the guard's check visible to the lawyer.
- **More of the Schedule.** 16 articles cover the common money, contract, property and appeal cases; each new article needs its own legal checks before it is added.

## Sources

- HackCulture, Adaptive Intelligence Challenge page (overview, rules, evaluation criteria, schedule): https://hackculture.io/hackathons/adaptive-intelligence-challenge
- Adaption, AutoScientist Challenge: https://adaptionlabs.ai/blog/autoscientist-challenge
- Carson Rodrigues, PolyChart write-up: https://carsonrodrigues.com/adaption-autoscientist and https://github.com/rodriguescarson/adaption-autoscientist-api
- N Divij, portfolio (2nd place, Legal): https://www.divijworks.com/
- Hugging Face model search for `adaption`: https://huggingface.co/models?search=adaption
- Padmini, Numeric Fact Checker v3: https://huggingface.co/Padmini1/adaption_numeric_fact_checker_v3_augm
- Pending cases (NJDG, about 5.03 crore): https://www.business-standard.com/india-news/10000-sc-cases-pending-over-10-years-80000-hc-cases-over-30-years-126080300335_1.html
