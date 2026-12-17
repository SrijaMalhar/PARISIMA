# Two counts of the same Act: a differential audit of PARISIMA's engine

PARISIMA's headline numbers are measured against gold case files whose last days come from `reckoner.py`. A reader that agrees with the Reckoner 99.7% of the time is only as right as the Reckoner: if the engine were wrong in a corner of the Limitation Act, the gold would be wrong in the same corner and no accuracy figure would move. Nothing in the benchmark tests the count itself.

So PARISIMA ships a second implementation. [`oracle.py`](../oracle.py) counts the same statute by a different route: where the Reckoner computes a date and patches it with arithmetic, the Oracle walks the calendar one day at a time from the day after time started and stops when the prescribed number of **countable** days has been spent, treating every excluded stretch (s.12(2), s.14, the Supreme Court's COVID-19 order) as days that simply do not count. The two share the Act's text and PARISIMA's six published assumptions A1-A6, which are a lawyer's reading of ambiguous points rather than implementation detail; they share no function, no control flow and no date arithmetic. Produced by `python eval/oracle_diff.py`; no model and no network.

## What the audit found

On **5,098 gold case files** the two counts agree on status, last day and verdict in **5,027 (98.61%)** and differ in **71**.

| Corpus | Case files | The two counts differ |
|---|---|---|
| the 3,000 gold case files | 3,000 | 41 |
| the Hard-set gold case files | 1,500 | 24 |
| PARISIMA-Bench 299 | 299 | 3 |
| the date-shifted 299 | 299 | 3 |

Every one of the 71 is the same thing: **an excluded stretch meeting another exclusion**. The Reckoner applies exclusions in a fixed order, as additions to a date, so a day that two exclusions both cover is excluded twice; the Oracle removes days from a set, so a day is either countable or it is not.

| What goes wrong | Cases | Direction |
|---|---|---|
| excluded stretches overlap each other or the Supreme Court's window, so days are excluded twice | 57 | the Reckoner gives more time than the Act allows (55 of 57) |
| the exclusion pushes expiry inside the window, and the order's 90-day floor is never re-applied | 12 | the Reckoner bars a claim the Supreme Court's order keeps alive |
| the order's 90-day floor is taken first and the excluded days are then added on top of it | 2 | the Reckoner gives more time than the order allows |

In **57** the Reckoner's last day is later than the Oracle's, which is the direction that matters to a client: a deadline that has already passed is reported as still open. In **14** it is earlier, which bars a claim the Supreme Court's order keeps alive. The gap is 5 days at its smallest, 46 at the median and 800 at its largest. Articles 116(a) and 116(b) carry 45 of the 71, because an appeal is the proceeding where a certified copy and a thirty- or ninety-day period meet.

## The three readings, worked

**A day excluded twice.** In `pj00012` a decree of 01.10.2021 is appealed to a district court: thirty days under Article 116(b), and a certified copy applied for on 08.10.2021 and ready on 30.11.2021. Every one of those 54 days falls inside 15.03.2020 to 28.02.2022, which the Supreme Court had already excluded. The Reckoner takes the order's floor, 29.05.2022, and adds the 54 days on top: 22.07.2022. The Oracle counts the copy days as days that were not counting anyway and stops at the floor: 30.05.2022 (29.05.2022 is a Sunday, so s.4 carries it to the Monday). The appellant is told he has 53 days he does not have.

**A floor never re-applied.** In `pj00074` time ran from 18.02.2016 on a suit for specific performance, and 443 days were spent in a court without jurisdiction. The Reckoner excludes them and lands on 06.05.2020, a date inside the window the Supreme Court excluded, and never looks again: the suit is reported barred. The order says that where limitation would have expired inside that window the party has ninety days from 01.03.2022, so the Oracle's answer is 30.05.2022 and the suit is in time. This is the opposite error and the rarer one, and it is the error that loses a client a live claim.

**A floor taken before the exclusion.** In `pj02448` a High Court appeal has a 90-day period expiring 16.03.2020, one day inside the window, and 49 days of certified-copy time before it. The Reckoner applies the floor to the raw balance and then adds the 49 days: 18.07.2022. Counted as days, the balance including the exclusion is 51 days, which is less than the floor's ninety, so the floor governs and nothing is added: 30.05.2022.

## What this does, and does not, change

It does not move a single published number. `judge()` runs the engine on the reader's **own case file** and compares the result with the gold label, so an engine that is wrong in the same way on both sides cancels. Re-scoring every saved answer with the Oracle in place of the Reckoner, on both sides, gives the same figures to the case:

| System | Exact last day (Reckoner) | Exact last day (Oracle) | Dangerous (Reckoner / Oracle) | Guard: given / right, either engine |
|---|---|---|---|---|
| PARISIMA 4B (released) | 298 / 299 | 298 / 299 | 0 / 0 | 259 / 259 |
| PARISIMA 4B, 4-bit GGUF on a CPU | 286 / 299 | 286 / 299 | 7 / 7 | 245 / 245 |
| untrained base, told the rules | 116 / 299 | 116 / 299 | 14 / 14 | 99 / 96 |

And the deadline envelope had already covered it. In **all 57** of the cases where the Reckoner gives more time than the Act allows, the earliest last day the envelope admits is on or before the Oracle's: exactly the same day in 46, earlier in 11. The reason is not luck. Every one of these errors rests on an excluded stretch under s.12(2) or s.14, and the envelope's conservative reading is the one that withdraws that exclusion, because a client's account cannot establish that the copy was duly applied for or the earlier court approached in good faith. A lawyer working to the envelope would not have been misled by this bug for a single day. The envelope was built as a hedge against facts the Act makes conditional; it turns out to be a hedge against the engine as well.


That is the result worth keeping: **PARISIMA's measured accuracy does not depend on which of the two independent implementations of the Act is used to measure it**, because the reader is scored on the facts it extracts and not on arithmetic it never does. The same cannot be said of a system that outputs a date.

What it does change is the legal correctness of 71 of the 5,098 last days in the gold, and of the Reckoner on those facts. All 71 published labels follow the Reckoner. They are left as they are: the datasets on Hugging Face and Kaggle, the notebooks and the frozen hashes in [`bench_manifest.md`](bench_manifest.md) are what the submission was measured on, and quietly changing 71 labels hours before a frozen deadline would make the repository disagree with every copy of it. The full list of affected ids, with both last days and both verdicts, is in `results/oracle_diff.json`, and [`test_oracle.py`](../test_oracle.py) pins the set: if a later change to either engine adds a disagreement, removes one, or moves a date in one, the test fails in CI. The fix itself is one line of design rather than one line of code, and it is written up in [`docs/decisions.md`](../docs/decisions.md): exclusions have to be held as a set of days and spent, not as numbers added to a date.

## Why this is worth a file

Every entry in a legal-reasoning benchmark has the same hidden assumption: that its own gold is right. The usual defences are a human annotator, who is one person's reading, or agreement between two models, which is agreement about text and not about law. A second implementation of the statute is neither: it is a check that can fail, that fails loudly, and that found something. 1.4% of PARISIMA's gold rests on an interaction between two exclusions that no accuracy figure could ever have shown.

Nor does any of it rest on this repository's own reading of the law. The operative directions of the Supreme Court's order of 10.01.2022, in its own words, and the Delhi High Court applying them in Dr. Reddys Laboratories (21.03.2022), are set against each finding in [`docs/covid_order.md`](../docs/covid_order.md), which also records the one place PARISIMA is a day short and why s.4 keeps that day away from a client.

