# HackCulture submission text (draft; numbers in [brackets] are filled from the Kaggle run)

## Idea description

**PARISIMA: is it too late to go to court?** Every civil case in India must first clear the Limitation Act, 1963: a suit, appeal or application filed one day late is dismissed, even if no one objects (Section 3). About 5 crore cases are pending in Indian courts, and the first question a lawyer answers in each new one is the last day to file.

PARISIMA answers it from the client's own words, in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. A Qwen3.5-4B reader, trained with Adaption AutoScientist on 1,390 engine-verified rows, turns the account into a case file. A grounding guard checks that file against the account, with no model involved: every date must appear in the client's words, the dates must be in a possible order, and the appeal court must match. Only then does the Reckoner, a deterministic engine for 16 articles and Sections 3 to 19 (including the Supreme Court's COVID-19 order), compute the last day, and a limitation note tells the lawyer what to do next (Section 5 condonation for late appeals and applications, never for suits).

**Results.** On 299 held-out accounts in 7 languages, the trained 4B reader gets the exact last day right in 99.7% of cases (94.3% for the smaller 1,390-row model), against 0.0% for the untrained base on the same cases (298 cases fixed, 0 broken, exact McNemar p = 3.9e-90) and 58.2% for the best of 9 large hosted models. The Reckoner agrees with 13 of 13 real Supreme Court and Delhi High Court verdicts. The guard cut wrong deadlines from hosted readers from 36 to 5 and dangerous ones (more time than the law gives) from 33 to 3, without flagging any of the 299 correct case files.

**Adaption, used for real.** Invent (multilingual jobs in all 22 scheduled languages, every label audited: 34% of one set and 0% of six others pass the checker, so invented labels are not trusted), Expand (verified rows translated into 10 languages, then grown to 20,000 rows), Forge on the Limitation Act PDF itself (20,000 statute-grounded answers under a Blueprint), Adaptive Data (2 datasets), Visualize (it showed the rewrites changed the legal article in 34% of rows), a live self-improving stack, and AutoScientist (7 runs: a 2B to 120B size study, a 10-language model, and an ablation on the rewrites: the AutoScientist judge scored it 89.1% against 68.6%, and exact accuracy on the benchmark was 50.2% against 94.3% for the same model trained on the verified rows (132 cases only the verified model got right, 0 the other way, p = 3.7e-40)).

**Offline.** The 4-bit GGUF on a 4-thread CPU got the exact last day right in 95.9% of 49 cases (7 per language), with 0 dangerous errors; with the guard, 46 of 46 answers were right and 3 were held for a human. The best hosted model on the same 49 cases scored 59.2%.

**Released openly.** Weights on Hugging Face and Kaggle, both training datasets, PARISIMA-Bench (299 cases, a date-shifted metamorphic split, 11 real judgments and 5,382 hosted-model answers), a Kaggle notebook that reproduces every number, a 4-bit GGUF build that runs offline on a laptop so a client's privileged account never leaves it, and a live demo of the real model on a free CPU.

## Links to paste

- Kaggle: [head-to-head notebook link] (main), model: https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e
- Hugging Face: https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction
- GitHub: https://github.com/SrijaMalhar/PARISIMA
- Additional URLs: live Space [link], PARISIMA-Bench (HF and Kaggle) [links], training datasets [links], GGUF build https://huggingface.co/Srija9632/parisima-reader-4b-GGUF, offline notebook [link], LinkedIn post [link]

## 90-second demo video script

| Time | Screen | Voice-over |
|---|---|---|
| 0 to 10 s | A Hindi client message on screen | "A client in Bhopal writes in Hindi: the district court ruled against him and he wants to appeal. Is it too late?" |
| 10 to 30 s | Live Space: paste, click, case file appears | "PARISIMA's 4B model, trained with Adaption, reads the account on a plain CPU and writes a case file: article 116(b), decree date, filing date." |
| 30 to 45 s | Guard panel, then last day and note | "Before any deadline, a guard checks every date against the client's words and the appeal court. Then a rule engine counts the days the way the Act does and writes the note a lawyer keeps." |
| 45 to 60 s | Leaderboard chart | "On 299 accounts in 7 languages, it gets the exact last day right 99.7% of the time. The best of nine large hosted models: 58%." |
| 60 to 75 s | Guard numbers, real-cases table | "The guard stopped 30 of 33 deadlines that would have given clients more time than the law allows, and the engine agrees with 13 of 13 real court verdicts." |
| 75 to 90 s | Laptop terminal, offline run | "And it runs fully offline, so a client's account never leaves the lawyer's laptop. PARISIMA: built on Adaption, released openly." |
