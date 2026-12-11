<!-- Slide number: 1 -->
137
ADAPTIVE INTELLIGENCE CHALLENGE 2026  ·  BUILT ON ADAPTION
PARISIMA
परिसीमा  ·  the Hindi title of the Limitation Act, 1963
articles in the Schedule. Nine different clocks.
A small model that can tell when it is too late to go to court
Srija Malhar  ·  B.Tech CSE, Jain University, Bengaluru  ·  December 2026

### Notes:
PARISIMA is the Hindi name of the Limitation Act. The project asks one narrow, high-stakes question: given the facts of a case, is it still alive in law, or has the clock already run out? The number on the right is the reason this is hard: the Schedule has 137 articles, and between them they use nine different durations.

<!-- Slide number: 2 -->
SECTION 3  ·  THE BAR OF LIMITATION
A late case is lost before anyone reads it
Section 3 of the Limitation Act directs the court to dismiss a suit filed after its time, even if the other side never raises the point.
 
For a suit there is no second chance: Section 5 lets a court forgive delay only in appeals and applications.
 
So the first question in every civil matter is not who is right. It is whether the clock still runs.
4,76,57,328
cases pending in India's district and subordinate courts
63,66,023
cases pending across the 25 High Courts
National Judicial Data Grid figures given to Parliament by the Ministry of Law and Justice; High Court count as on 31 December 2025.
2

### Notes:
Limitation is a gate, not a defence the other side has to remember. Section 3 makes the court check it on its own. And for suits, Section 5's power to condone delay does not apply. With nearly 4.77 crore cases pending in the district judiciary and 63.7 lakh in the High Courts, a wrong count at the start of a case is very expensive.

<!-- Slide number: 3 -->
THE SCHEDULE  ·  ARTICLES 1 TO 137
One Act, 137 articles, nine different clocks

### Chart: Period clauses in the Schedule, by length (count in brackets)

| Category | Other periods | Three years |
| --- | --- | --- |
| 10 days (1) | 1.0 | 0.0 |
| 30 days (15) | 15.0 | 0.0 |
| 60 days (7) | 7.0 | 0.0 |
| 90 days (5) | 5.0 | 0.0 |
| 1 year (15) | 15.0 | 0.0 |
| 2 years (3) | 3.0 | 0.0 |
| 3 years (83) | 0.0 | 83.0 |
| 12 years (15) | 15.0 | 0.0 |
| 30 years (4) | 4.0 | 0.0 |

83 of 148
period clauses give three years, which is why a three-year guess sounds right and is often wrong.
1,095×
the gap between the shortest clock (10 days, Article 118) and the longest (30 years).
8 articles
carry more than one clock; which one runs depends on who sues and what they ask for.
Source: Schedule to the Limitation Act, 1963, tabulated for this project. One count per period clause; 148 clauses across 137 articles.
3

### Notes:
I counted every period clause in the Schedule myself. Three years dominates, 83 of 148 clauses. That is exactly the trap: a general model, or a tired junior, defaults to three years. But the same Schedule has a 10-day clock for leave to defend a summary suit and 30-year clocks for the Government. Eight articles hold several clocks at once.

<!-- Slide number: 4 -->
HOW A LAWYER COUNTS
Four questions stand between the facts and a date
1
2
3
4
Which clock?
When did it start?
What paused or restarted it?
Is the filing inside it?
One of 137 articles
Third column of the Schedule, with Section 12(1)
Sections 4 to 24, and the Supreme Court's COVID-19 order
Last day against filing day
The same unpaid bill falls under different articles depending on how the sale was agreed.
The start is usually an event, such as the end of a credit period, not a date someone writes down.
A signed acknowledgment restarts the clock, but only if it is made before the period expires.
One day either side decides the case.
A miss at any step carries through to the date, so PARISIMA is graded at every step, not only on the final verdict.
4

### Notes:
This is how a careful lawyer actually works out limitation. Each step has its own law and its own trap. Calculators online only help with the last step, and only if you already know the article and the start date. The hard part is steps one to three.

<!-- Slide number: 5 -->
WORKED EXAMPLE  ·  ARTICLE 15 WITH SECTIONS 4 AND 18
One signed letter, two different fates
Goods sold on credit; the buyer had to pay by 31 May 2023. Article 15 gives three years from the end of the credit period. The seller sues on 20 April 2027. Only the date of the buyer's signed letter changes.
Suit filed
20 Apr 2027
In time · 330 days spare
Section 18: fresh three years
Letter signed
15 Mar 2025
Clock starts 31 May 2023
Last day 15 Mar 2028
31 May 2026 is a Sunday; Section 4 carries it to the day the court reopens (here Mon 1 Jun 2026)
Time-barred · 323 days late
Letter signed
10 Jun 2026
✕
Letter after expiry cannot restart the clock
2023
2024
2025
2026
2027
2028
Illustrative facts. Section 18 needs a written acknowledgment, signed by the party, made before the period expires. Dates computed by code.
5

### Notes:
Same goods, same buyer, same filing date. In case A the buyer signed a letter admitting the debt on 15 March 2025, before the three years ran out, so Section 18 starts a fresh three years and the suit is in time with 330 days to spare. In case B the letter comes on 10 June 2026, after the period had already expired, so it cannot revive anything and the suit is 323 days late. A model has to notice the order of two dates buried in a story, in any language. That is what we train.

<!-- Slide number: 6 -->
WHAT THE RESEARCH SHOWS
General models stumble on legal time
under 25%
TALD-Bench, 2026 · 51,956 Chinese civil judgments
Nine LLMs pick the right version of the law over 70% of the time when the new law applies, but under 25% when the older law governs.
61.2%
Time as Structure, 2026 · UK Employment Appeal Tribunal
Direct LLM answers on 427 generated deadline cases. A model-plus-engine pipeline reaches 90.2% when it answers, but abstains on about two thirds.
Not solved
LexKairos, 2026 · Chinese statutes and cases
Even the strongest model tested shows clear limits on precise time-limit recall and complex time-limit reasoning.
Structure fixes the arithmetic. The studies we found test general models; none trains a reader for this, and none covers Indian limitation law.
6

### Notes:
Three independent 2026 studies point the same way. Models know legal rules in isolation but get time wrong. The UK study is the closest to ours: letting code do the date arithmetic helps a lot, but its untrained reader gave up on about two thirds of cases. That is the gap PARISIMA attacks: train the reader so it gives up less, and do it for Indian law.

<!-- Slide number: 7 -->
PRIOR WORK
What exists, and the gap PARISIMA fills

|  | Online limitation calculators | IL-TUR (ACL 2024) | TALD-Bench (2026) | Time as Structure (2026) | PARISIMA |
| --- | --- | --- | --- | --- | --- |
| Indian law | Yes | Yes | No, China | No, UK | Yes |
| Reads the facts of a case | No, you enter dates | Yes | Yes | Yes | Yes |
| Computes a filing deadline | Yes, from your start date | No | No, picks a law version | Yes | Yes |
| Chooses the article itself | No, you choose | No | Not applicable | Not applicable | Yes, all 137 |
| Trains and releases a model | No | Baselines | Evaluates 9 LLMs | Tests 4 LLMs | Yes, open weights |
| Indian languages | Not stated | Some tasks | No | No | 7 planned |
| Checked against court rulings | No | Yes, other tasks | 51,956 judgments | 7 rulings | Target: 100 |

7

### Notes:
This is the honest map. Calculators exist but they assume you already know the article and the start date, which are the hard parts. IL-TUR is the main Indian legal NLP benchmark, but none of its tasks is limitation. The Chinese and UK studies prove the problem is real and unsolved, but they are not Indian law, and they test models rather than train one. As far as I could find, nothing puts all of it together for India yet.

<!-- Slide number: 8 -->
ARCHITECTURE
Read, then reckon
Case narrative
Reader
Case file
Reckoner
Answer
In English, Hindi, Kannada, Marathi, Tamil, Telugu or Bengali
PARISIMA's trained model: Qwen3.5-4B with a LoRA adapter from Adaption AutoScientist
Proceeding, article, start event and date, pauses and restarts, filing date, missing facts
Deterministic engine; every step tied to a section of the Act
Last day, in time or barred, days to spare, and the reasons in the user's language
If a fact is missing, it asks for it: "On what date did the buyer sign the letter?"
The model never does date arithmetic.
The engine never guesses a fact.
8

### Notes:
The design splits the job along the line where each part is reliable. Reading messy facts and choosing among 137 articles needs a trained model. Counting days, applying Section 12 and Section 4, and the COVID-19 exclusion is arithmetic, so code does it, and every step cites its section. When a fact is missing, PARISIMA asks instead of guessing, which is how it aims to answer more often than the UK pipeline did, without inventing dates.

<!-- Slide number: 9 -->
DATA  ·  BUILT ON ADAPTION
A dataset that did not exist before this project
01
Forge
The Act's sections and Schedule become 137 article cards, each with its period and start rule.
HELD OUT
Court rulings
02
Blueprint
Fixes the output contract: case file only, every field sourced, no invented dates.
Facts and outcomes taken from Supreme Court and High Court judgments that decided a limitation question. Target: 100 cases. Never used in training; scored once, at the end.
03
Invent a Dataset
Writes case stories per article and per event: acknowledgment, part payment, wrong court, court closed, COVID-19 window.
04
Reckoner labels
Every answer is computed by code, so no label depends on a model's opinion.
05
Counterfactual twins
Each story is copied with one date moved across the boundary, so the verdict flips.
06
Expand
Hindi, Kannada, Marathi, Tamil, Telugu and Bengali versions; a check confirms every date survives.
The ruling is the ground truth.
07
Visualize
Audits coverage by article, event and language; thin spots go back to Invent.
9

### Notes:
Every stage uses a part of the Adaption platform for what it is good at, which is one of the five judging criteria. The key design choice is that labels come from the Reckoner, not from a language model, so the training data has no label noise. Counterfactual twins force the model to look at dates instead of guessing from the story. The final exam is real: judgments where a court actually decided limitation, kept out of training.

<!-- Slide number: 10 -->
PARISIMA-BENCH
Graded at every step, not only on the verdict
FIVE CHECKS ON EVERY CASE

| Test set | What it proves |
| --- | --- |
| Same distribution as training | It learned the task |
| Counterfactual twins | It reads dates, not story patterns |
| Articles never seen in training | It generalises across the Schedule |
| Six Indian languages | It works for people who do not write in English |
| Court rulings | It agrees with judges, not only with our engine |

Article chosen
1
Start date
2
Last day, exact to the day
3
Verdict: in time or barred
4
Asks when a fact is missing
5
Compared against: the untrained Qwen3.5-4B answering directly; the same model feeding the Reckoner; a much larger hosted model; and PARISIMA at 0.8B, 4B and 9B. Every rate is reported with a 95% confidence interval.
10

### Notes:
The bench separates the five ways a limitation answer can go wrong, so a judge can see exactly where the gain comes from. The five test sets each answer one doubt a sceptical judge would raise. And the baselines include the strongest honest comparison: the same base model with the same engine but no training. If PARISIMA beats that, the gain is the training, not the engine.

<!-- Slide number: 11 -->
ABLATIONS
Four experiments that explain the result

| Question | Comparison, same recipe and test set | Scored on |
| --- | --- | --- |
| Does Adaptive Data matter? | Raw invented stories against the same stories after Adaptive Data | All five checks |
| Do the twins teach boundaries? | Training with and without counterfactual twins | Twins split |
| Does Expand carry across languages? | English-only training against multilingual training | Six-language split |
| How small can it go? | 0.8B against 4B against 9B, identical data | Court rulings and twins |

Why the 0.8B row matters: a model that small can run on a legal-aid volunteer's laptop, with no client facts leaving the device.
11

### Notes:
A past Adaption challenge winner stood out by explaining why the model worked, with a controlled study, not just a headline number. These four comparisons each change one thing. Together they show the value of each Adaption feature, which also speaks directly to the platform-use criterion.

<!-- Slide number: 12 -->
OPEN RELEASE
Index of the paper-book

| No. | Item | Filed at | Lets a judge |
| --- | --- | --- | --- |
| 1 | Model weights: LoRA adapter and merged model | Hugging Face and Kaggle | Run it on any case |
| 2 | PARISIMA-Bench with its data card | Hugging Face and Kaggle | Re-score any model, including ours |
| 3 | Reckoner engine with its tests | GitHub | Audit every rule against the Act |
| 4 | Reproduction notebook | Kaggle | Regenerate every number in the model card |
| 5 | Model card with a list of known failures | Hugging Face | See where it is wrong before trusting it |

The challenge asks for open weights on both Kaggle and Hugging Face, a model card, documentation and reproducible results. Items 1, 4 and 5 meet that; items 2 and 3 go beyond it.
12

### Notes:
In Indian courts a paper-book is the indexed bundle filed with an appeal. This slide uses the same idea: everything a judge needs to check the work, and where it is filed. The release is built so that nobody has to take my word for any number.

<!-- Slide number: 13 -->
LIMITS AND SAFEGUARDS
Where PARISIMA stops, and says so
Decision support
It tells a lawyer or legal-aid volunteer what to check and which section applies. The decision stays with them.
Missing facts
It asks for the date it needs instead of filling one in.
Special laws
Where another statute sets its own period (Section 29(2)), it names that statute instead of applying the Schedule.
Suits are not appeals
It never suggests condoning delay in a suit; Section 5 reaches only appeals and applications.
Unsettled points
Where courts disagree, it flags the disagreement rather than choosing a side.
13

### Notes:
A legal tool that sounds confident and is wrong is worse than no tool. These five rules are written into the Blueprint and the training data, and each one is tested on the bench. The abstention check on the bench slide measures rule two directly.

<!-- Slide number: 14 -->
12 TO 17 DECEMBER 2026
Six days, one gate each
Sat 12
Sun 13
Mon 14
Tue 15
Wed 16
Thu 17
Reckoner core and first Invent batch
Twins and Expand into six languages
AutoScientist runs at 0.8B, 4B and 9B
Court-ruling set and full evaluation
Ablations, Visualize audit, cards
Release and final submission
GATE
GATE
GATE
GATE
GATE
GATE
Engine reproduces the worked example
Every date survives translation
Beats the untrained base on twins
Every rate has an interval
Notebook reproduces all numbers
Submitted before 11:59 PM IST
The HackCulture form locks once submitted, so the release goes in after the notebook has rerun cleanly, not before.
14

### Notes:
Each day ends with a gate, a check that has to pass before the next day starts. That keeps a six-day build honest. The final submission goes in only after the notebook reproduces the numbers, because the form cannot be edited after it is sent.

<!-- Slide number: 15 -->
WHAT SUCCESS WILL LOOK LIKE
Targets, to be measured and reported in full
85%+
95%+
100
exact last day on counterfactual twins
of cases with a missing date answered with a question, not a guess
court rulings scored once, every miss explained in the model card
Time is the one defence that no argument can answer. PARISIMA is built so that nobody loses it by miscounting.
These are targets set before training, not results.

### Notes:
I am stating targets before training, on purpose, the same way a pre-registered study would. Whatever the numbers turn out to be, they will be reported with intervals, and every miss on the court rulings will be explained in the model card.

<!-- Slide number: 16 -->
REFERENCES
Sources
The Limitation Act, 1963 (Act 36 of 1963), India Code; Hindi title परिसीमा अधिनियम, 1963. Schedule as published by the Income Tax Department.
Supreme Court of India, In Re: Cognizance for Extension of Limitation, M.A. 21 of 2022 in SMW(C) 3 of 2020, order of 10 January 2022.
Ministry of Law and Justice, reply in Parliament on pending cases (National Judicial Data Grid), as reported by LatestLY.
Joshi et al., IL-TUR: Benchmark for Indian Legal Text Understanding and Reasoning, ACL 2024.
When Do LLMs Apply the Wrong Law? Diagnosing LLM Failures in Temporal Legal Reasoning, arXiv:2608.14610, 2026.
LexKairos: Benchmarking Legal Temporal Capabilities in LLMs, arXiv:2608.09106, 2026.
Time as Structure: A Temporal Backbone for Extraction and Reasoning over Legal Documents, arXiv:2608.15270, 2026.
Adaption documentation: AutoScientist, Adaptive Data and supported models, docs.adaptionlabs.ai.
HackCulture, Adaptive Intelligence Challenge: rules, evaluation criteria and submission guidelines, hackculture.io.
16

### Notes:
Every number in this deck comes from one of these sources, or from the Schedule tabulation and date arithmetic done for this project, which will be published with the code.
