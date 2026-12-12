# Invent spec v3 variants

All five multilingual Invent jobs start from `invent_spec_v3.md` (ten languages plus code-mixed text, the reader's JSON schema, the article-to-trigger table and the event list). Each job changes one section to aim at a weakness.

| Job | Rows | What changes from v3 | Weakness it targets |
|---|---|---|---|
| `parisima_indic_native_a` | 5,000 | nothing (balanced mix) | accounts written natively, not translated |
| `parisima_indic_hard_b` | 5,000 | 10% no events; acknowledgments (a third after the period ran out), part payments, wrong-court time, certified copies, legal disability; two thirds of rows within 10 days of a 30-day, 90-day, 3-year or 12-year boundary | clock-pausing and restarting events, near-boundary dates |
| `parisima_indic_appeals_c` | 2,720 | only Articles 116(a), 116(b), 123 and 137; 116(a) and 116(b) accounts alike except for the court named; 40% certified-copy time; filing within 5 days of the 30 or 90-day mark | the 116(a)/116(b) slip seen in the offline run (Bengali, Hindi, Telugu) |
| `parisima_indic_ask_d` | 5,000 | in 60% of rows a needed date is vague ("sometime in March 2021", "after Diwali") or missing, and must be null and named in missing_facts; a partial date is never turned into a full date; 40% give every date, so the model also learns not to ask needlessly | asking instead of guessing |
| `parisima_indic_documents_e` | 4,850 | each prompt is a document (WhatsApp export with timestamps, email thread, legal notice, intake form, decree extract, receipt summary) with distractor dates that must not reach the JSON | real-world inputs and irrelevant dates |

| `parisima_indic_preference_p` | 4,890 pairs | preference pairs: the chosen file is correct; the rejected file differs by exactly one dangerous mistake (116(a)/(b) swapped, oral promise recorded as signed, a vague date guessed, a distractor date used as the trigger, a fixed-date loan as Article 19, excluded time dropped, day and month swapped) | preference tuning aimed at the errors that cost a client the case |

Every invented row is screened by `tools/verify_invented.py` before it is used for training.
