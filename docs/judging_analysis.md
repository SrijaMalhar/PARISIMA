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

| Criterion | PARISIMA today | PARISIMA after the plan | Rohit | Srajan | Padmini |
|---|---|---|---|---|---|
| C1 Improvement over baseline | 10 | 18 (if the Kaggle numbers are strong) | 19 | 18 | 17 |
| C2 Dataset quality and originality | 13 | 19 | 16 | 17 | 16 |
| C3 Real-world applicability | 16 | 19 | 17 | 15 | 13 |
| C4 Use of Adaption's tools | 15 | 18 | 17 | 14 | 14 |
| C5 Open release quality | 8 | 19 | 18 | 17 | 16 |
| **Total** | **62** | **93** | **87** | **81** | **76** |

Why today is lower than the 74 I gave this morning: the official criteria give release quality a full fifth, and checking showed that **neither training dataset is published on Hugging Face or Kaggle, there is no public repo, no public demo, and the head-to-head notebook has not been run.** All of that is fixable in a day, and none of it needs credits.

Honest limit: nobody can promise a one-sided win. The decisive unknown is C1, the Kaggle result. Everything else below is in our control.

## 5. What no other entry has

1. **The answer is computed by law, not guessed by a model.** The Reckoner agrees with 11 of 11 real Supreme Court and Delhi High Court verdicts (6 of 6 last days where the court stated one), holds 12 of 12 legal properties on 4,000 random cases, and its Python and JavaScript versions agree on 3,011 of 3,011 cases.
2. **A head-to-head against 9 large hosted models in 2 modes (18 configurations)** on the same 299 cases, with per-case answers published and significance tests. The best entries compare against 1 or 2 models.
3. **A safety metric, not only accuracy.** "Dangerous errors" (telling a client they have more time than the law gives): 201 when hosted models compute dates themselves, 33 when they only read and the Reckoner computes (down 84%).
4. **The judge-versus-truth ablation.** Adaption's own AutoScientist judge gave the model trained on Adaptive Data rewrites an 89.1% win rate, against 68.6% for the verified data, although Visualize showed those rewrites changed or erased the legal article in 473 of 1,390 rows (34%). The head-to-head notebook now tests both models on exact last days. Either outcome is a finding Adaption will care about.
5. **Offline and private.** A GGUF build that runs on a laptop, so a client's privileged account never leaves the lawyer's machine, with the cost of quantization measured on real cases. The pipeline is already proven end to end on a tiny model of the same architecture.
6. **Seven Indian languages** (English, Hindi, Marathi, Tamil, Telugu, Kannada, Bengali) and a problem with scale: about 5 crore cases are pending in Indian courts, and limitation is the first bar every civil case must clear.

## 6. The plan, in order of points per hour

| # | Action | Criteria | Who | Time | Proof it is done |
|---|---|---|---|---|---|
| 1 | Run `eval/parisima_headtohead_kaggle.ipynb` on Kaggle (T4, Internet on), save with outputs, make public | C1, C5 | Srija | 1 to 2 h of GPU | Public notebook link with the ranked table |
| 2 | Export the ablation model to Kaggle from Adaption (AutoScientist tab, Kaggle, Public), attach it to the notebook before step 1 | C1, C4 | Srija | 10 s plus a few minutes | Notebook prints the ABLATION line |
| 3 | Export both training datasets from Adaption's Share tab to Hugging Face and Kaggle (Public) | C2, C5 | Srija | 5 min | Dataset pages exist; Adaption adds its quality cards |
| 4 | Upload `release/bench/` to Hugging Face and Kaggle as PARISIMA-Bench | C1, C2, C5 | Srija | 10 min | Dataset pages exist |
| 5 | Create a static Hugging Face Space from `release/space/` | C3, C5 | Srija | 5 min | Public demo link |
| 6 | Push the repo to GitHub | C5 | Srija | 5 min | Repo link |
| 7 | Run `offline/parisima_offline_gguf_kaggle.ipynb`; upload the GGUF bundle | C3, C5 | Srija | 60 to 90 min | GGUF repo and offline results |
| 8 | Fill results into the model cards, README, demo and benchmark card; paste the cards on HF and Kaggle | C1, C5 | Claude writes, Srija pastes | 1 h | Cards show real numbers |
| 9 | Full decontamination audit of all 3,317 training rows once the datasets are public | C2 | Claude | 30 min | Audit table in the README |
| 10 | Write the submission description and a 60 to 90 second demo video script | C3, C5 | Claude | 1 h | Text ready to paste |
| 11 | Submit once, after everything above is public | all | Srija | 10 min | Before 17 Dec, 11:59 PM IST |

## 7. Risks

- **C1 is not yet measured.** If the 4B reader is weaker than the AutoScientist win rate suggests, the story still rests on the Reckoner, the safety metric and the ablation, but C1 drops.
- **T4 GPUs have no bfloat16.** Both notebooks smoke-test float16 and fall back to float32.
- **The page says the challenge is "aimed at working professionals".** It is open globally and does not exclude students, but strong evidence matters even more.
- **Submissions cannot be edited.** Submit once, last, with every link public.

## Sources

- HackCulture, Adaptive Intelligence Challenge page (overview, rules, evaluation criteria, schedule): https://hackculture.io/hackathons/adaptive-intelligence-challenge
- Adaption, AutoScientist Challenge: https://adaptionlabs.ai/blog/autoscientist-challenge
- Carson Rodrigues, PolyChart write-up: https://carsonrodrigues.com/adaption-autoscientist and https://github.com/rodriguescarson/adaption-autoscientist-api
- N Divij, portfolio (2nd place, Legal): https://www.divijworks.com/
- Hugging Face model search for `adaption`: https://huggingface.co/models?search=adaption
- Padmini, Numeric Fact Checker v3: https://huggingface.co/Padmini1/adaption_numeric_fact_checker_v3_augm
- Pending cases (NJDG, about 5.03 crore): https://www.business-standard.com/india-news/10000-sc-cases-pending-over-10-years-80000-hc-cases-over-30-years-126080300335_1.html
