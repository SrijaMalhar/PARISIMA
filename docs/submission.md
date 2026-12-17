# HackCulture submission text

## Idea description

**PARISIMA: is it too late to go to court?** Every civil case in India must first clear the Limitation Act, 1963: a suit, appeal or application filed one day late is dismissed, even if no one objects (Section 3). About 5 crore cases are pending in Indian courts, and the first question a lawyer answers in each new one is the last day to file.

PARISIMA answers it from the client's own words, in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. A Qwen3.5-4B reader, trained with Adaption AutoScientist on 1,927 engine-verified rows, turns the account into a case file. A grounding guard checks that file against the account, with no model involved: every date must appear in the client's words, the dates must be in a possible order, and the appeal court must match. Only then does the Reckoner, a deterministic engine for 16 articles and Sections 3 to 19 (including the Supreme Court's COVID-19 order), compute the last day, and a limitation note tells the lawyer what to do next (Section 5 condonation for late appeals and applications, never for suits).

**Results.** On 299 held-out accounts in 7 languages, the trained 4B reader gets the exact last day right in 99.7% of cases (94.3% for the smaller 1,390-row model), against 0.0% for the untrained base on the same cases (298 cases fixed, 0 broken, exact McNemar p = 3.9e-90) and 58.2% for the best of 9 large hosted models. All 299 test accounts are synthetic, so the real test is 23 client accounts written from real Supreme Court and Delhi court judgments, never trained on: the reader agrees with the court in 8 of 23 (the untrained base: 0 of 23) and the guard held 14 back for a lawyer. We report that gap rather than hide it. The Reckoner itself, given the court's facts, agrees with 26 of 26 verdicts. The guard cut wrong deadlines from hosted readers from 36 to 5 and dangerous ones (more time than the law gives) from 33 to 3, without flagging any of the 299 correct case files.

**Adaption, used for real.** Invent (multilingual sets in all 22 scheduled languages, every label audited: 34% of one set and 0% of six others pass the checker, so no invented row went into a released reader), Expand (verified rows translated into 8 languages and the benchmark into 3 more; an experiment, not in the released reader), Forge on the Limitation Act PDF itself (20,000 statute-grounded answers under a Blueprint), Adaptive Data (2 datasets), Visualize (it showed the rewrites changed the legal article in 34% of rows), a live self-improving stack, and AutoScientist (7 runs: a 2B to 120B size study, a 10-language model, and an ablation on the rewrites: the AutoScientist judge scored it 89.1% against 68.6%, and exact accuracy on the benchmark was 50.2% against 94.3% for the same model trained on the verified rows (132 cases only the verified model got right, 0 the other way, p = 3.7e-40)).

**Tested where it should fail.** Told the rules and shown three worked examples, the untrained base model reaches 38.8% on the same 299 accounts, so the 99.7% is 57 points of training on top of a fair baseline, not a comparison with a model that was never told the task (p = 2e-45 on the paired test). On 30 accounts whose disputes fall outside the 16 articles the engine covers, no deadline reached the lawyer in 26 of 30, and the 4 that did are named in the repo.

**Offline.** The 4-bit GGUF of the same reader (2.74 GB) on a 4-thread CPU got the exact last day right in 95.7% of all 299 cases (99.7% at full precision); with the guard it gave 245 deadlines and all 245 were right. The best hosted model on the same 299 scored 58.2%.

**Released openly.** Weights on Hugging Face and Kaggle, both training datasets, PARISIMA-Bench (299 cases, a date-shifted metamorphic split, a 300-case Hard set, 26 real judgments with 23 client accounts, and 5,382 hosted-model answers), Kaggle notebooks that load the weights from Kaggle Models and reproduce the numbers, and a 4-bit GGUF build that runs offline on a laptop so a client's privileged account never leaves it. Code, weights and data under Apache-2.0 (data CC BY 4.0).

## Links to paste

- Kaggle: https://www.kaggle.com/code/srijamalhar/parisima-headtohead-benchmark (main), model: https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a
- Hugging Face: https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract
- GitHub: https://github.com/SrijaMalhar/PARISIMA
- Additional URLs: live demo https://srijamalhar.github.io/PARISIMA/ (mirror https://huggingface.co/spaces/Srija9632/parisima), PARISIMA-Bench https://huggingface.co/datasets/Srija9632/parisima-bench and https://www.kaggle.com/datasets/srijamalhar/parisima-bench-indian-limitation-deadlines, training data https://huggingface.co/datasets/Srija9632/adaption-indian-civil-dispute-extraction, GGUF build https://huggingface.co/Srija9632/parisima-reader-4b-GGUF, real-judgments notebook https://www.kaggle.com/code/srijamalhar/parisima-real-judgments-kaggle-models-weights, offline notebook https://www.kaggle.com/code/srijamalhar/parisima-offline-4-bit-reader-on-a-cpu. Video (78 s, no sound needed): https://github.com/SrijaMalhar/PARISIMA/blob/main/assets/parisima_video.mp4 . Frozen benchmark hashes: https://github.com/SrijaMalhar/PARISIMA/blob/main/results/bench_manifest.md . Decisions log: https://github.com/SrijaMalhar/PARISIMA/blob/main/docs/decisions.md . The LinkedIn post link goes here once it is published.

## 90-second demo video script

| Time | Screen | Voice-over |
|---|---|---|
| 0 to 10 s | A Hindi client message on screen | "A client in Bhopal writes in Hindi: the district court ruled against him and he wants to appeal. Is it too late?" |
| 10 to 30 s | The live app with the real model (release/live_space, run locally): paste, click, case file appears | "PARISIMA's 4B model, trained with Adaption, reads the account on a plain CPU and writes a case file: article 116(b), decree date, filing date." |
| 30 to 45 s | Guard panel, then last day and note | "Before any deadline, a guard checks every date against the client's words and the appeal court. Then a rule engine counts the days the way the Act does and writes the note a lawyer keeps." |
| 45 to 60 s | Leaderboard chart | "On 299 accounts in 7 languages, it gets the exact last day right 99.7% of the time. The best of nine large hosted models: 58%." |
| 60 to 75 s | Guard numbers, real-cases table | "The guard stopped 30 of 33 deadlines that would have given clients more time than the law allows, and the engine agrees with 26 of 26 real court verdicts." |
| 75 to 90 s | Laptop terminal, offline run | "And it runs fully offline, so a client's account never leaves the lawyer's laptop. PARISIMA: built on Adaption, released openly." |
