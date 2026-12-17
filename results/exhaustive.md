# Every case file in a bounded space: the two counts, swept

[`results/oracle_diff.md`](oracle_diff.md) differs PARISIMA's engine against an independently written second count of the Limitation Act on the 5,098 gold case files PARISIMA ships, and finds 71 disagreements. Gold is a sample. It cannot say anything about the configurations it happens not to contain, and the interaction it exposed appears in only 1.4% of it, which is exactly the rate at which a sampled benchmark misses things.

So this sweep does not sample. It enumerates **every case file in a bounded domain**: all 16 articles the engine covers, 16 start dates chosen to sit on the statutory boundaries (a period wholly before the Supreme Court's excluded window, one expiring on its first day, one expiring deep inside it, one starting inside it, one anchored on the window's own last day, one wholly after it, and three 29 Februaries), and every arrangement of up to two events drawn from the 7 the case-file schema allows, at three offsets and three durations. That is **31,744 case files**, every one of them decided by both implementations. `python eval/exhaustive_diff.py`; no model, no network.

## The invariants hold everywhere

Three legal invariants were checked on all 31,744 case files under **both** counts: a last day is never a Sunday (s.4); filing on the last day is in time; filing the day after it is late. 
**0 breaks** in 190,464 checks.

## Where the two counts part, and how often

The two last days differ in **3,823 of 31,744 (12.0%)**, against 1.4% of the gold. That is the sweep earning its keep: the gold's rate is a property of how the gold was sampled, not of the engine. Aim at the boundaries and the same interaction is everywhere.

| Cause | Case files |
|---|---|
| a day excluded twice | 2,086 |
| the floor never re-applied | 788 |
| a stretch outside the run, added in full | 687 |
| the floor taken before the exclusion | 138 |
| the window's own last days treated as inside it | 124 |

Three of these are the causes the gold audit already named, and every one of the 3,823 is attributed: there is no unexplained remainder. Two of the causes the gold does not contain at all.

**The window's own last days treated as inside it.** A decree dated 28.02.2022, the final day of the Supreme Court's excluded period, has its thirty days running from 01.03.2022 anyway, so limitation never expires inside the window and the order's 90-day floor has nothing to bite on. The Reckoner applies it because the start date falls inside the window, and hands the appellant 60 days no court would give him. No sampled benchmark that does not deliberately anchor a case on 28.02.2022 can find that, and PARISIMA's does not.

**A stretch outside the run, added in full.** s.14 excludes the time a plaintiff spent prosecuting the wrong court, but only time that was running: a proceeding that ended before the period began, or on the day it began, cannot lengthen it. The Reckoner checks only that the stretch started before the last day, so it adds the whole of a stretch that lies before the start, or before a later s.18 restart. 687 case files, and none in the gold, which never places a prior proceeding before the event that starts time.

- **a stretch outside the run, added in full** — `113|2005-07-11|acknowledgment_signed+200&prior_proceeding_wrong_court+200`: the Reckoner says 2009-03-30, the Oracle 2009-03-28.
- **the floor never re-applied** — `113|2016-02-29|prior_proceeding_wrong_court+5+400`: the Reckoner says 2020-04-04, the Oracle 2022-05-30.
- **the floor taken before the exclusion** — `113|2017-03-14|acknowledgment_signed+5&prior_proceeding_wrong_court+200`: the Reckoner says 2022-07-29, the Oracle 2022-05-30.
- **a day excluded twice** — `113|2017-03-14|acknowledgment_signed+200&prior_proceeding_wrong_court+1100`: the Reckoner says 2022-11-16, the Oracle 2022-09-16.
- **the window's own last days treated as inside it** — `116(b)|2022-02-28|-`: the Reckoner says 2022-05-30, the Oracle 2022-03-30.

## What the benchmark covers, and what it does not

The same enumeration answers a question a benchmark cannot ask of itself. Call the *shape* of a case the article, where the period sits relative to the Supreme Court's window (wholly before, expiring inside, starting inside, wholly after), and which of the three conditional benefits are in play (a s.18 or s.19 restart, a s.12(2) or s.14 exclusion, a s.6 disability). The bounded domain reaches **448** shapes.

| | Shapes reached |
|---|---|
| The bounded domain | 448 |
| All 5,098 gold case files | 186 |
| PARISIMA-Bench 299 | 90 |
| Shapes the gold never reaches | 262 |

So **262 of 448** legally distinct shapes are absent from every gold file PARISIMA publishes, and a further 75 are represented by five cases or fewer. The gaps are not random: they are the combinations, a restart *and* an exclusion *and* a disability on the same facts, and almost anything anchored inside the Supreme Court's window. A model's accuracy on the 299 says nothing about them, which is worth saying out loud in a field where 99.7% is usually where the write-up stops. The full list is in `results/exhaustive.json` under `coverage.missing`, and it is the first thing the next version of the benchmark should be built from.

## Why a sweep and not more sampling

Random case files, which `test_properties.py` already generates 4,000 of, find the errors that are common. Enumeration over a domain chosen for its boundaries finds the errors that are rare and catastrophic, which in limitation law is the same list: every one of the five causes above lives within a few days of a statutory edge. The domain is bounded, so this is not a proof about the Act; it is the small-scope claim that if a counting error survives two independent implementations and 31,744 case files built on the edges, it is not in this part of the Act.

Each of the five causes is set against the words of the Supreme Court's order and of s.14 in [`docs/covid_order.md`](../docs/covid_order.md), so that none of them rests on this repository's own reading of the law.

