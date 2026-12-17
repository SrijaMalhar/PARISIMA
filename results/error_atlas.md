# Every error the released reader makes, classified

Produced by `python eval/error_atlas.py` from the saved answers; no model and no network. For every account the
reader gets wrong, the case file it wrote is compared with the gold case file field by field and the **first**
thing that differs is reported. The order is the order in which a difference decides the answer: the article
fixes the period, the start event fixes what the clock runs from, and so on down to the events. "Engine
disagreed" means the case file matches the gold exactly, so whatever went wrong was not the reader's doing.

| Cause | What it means | Errors across all three sets |
|---|---|---|
| **wrong article** | the Schedule article, which fixes the period and what starts it | 36 |
| **wrong start event** | what starts the clock | 17 |
| **wrong start date** | the date the clock starts from | 5 |
| **wrong filing date** | the date the case was filed | 2 |
| **event invented** | an event in the case file that the gold does not have | 31 |
| **event wrong** | an event of the right count but the wrong type, date or span | 5 |

## PARISIMA-Bench, 299 accounts, 7 languages

1 errors in 299 accounts; 0 of them dangerous (a deadline later than the law allows).
The grounding guard held 2 answers back for a lawyer, 1 of them wrong, so **0 of the 1 errors reached the lawyer as a deadline**.

| Cause | Errors |
|---|---|
| wrong start event | 1 |

| Account | Language | Cause | Gold article | Article read | Gold last day | Last day given | Dangerous | Reached the lawyer |
|---|---|---|---|---|---|---|---|---|
| `pj00321` | kn | wrong start event | 54 | 54 | 2019-01-24 | ask | no | no, held |

## PARISIMA-Bench Hard, 300 accounts with distractor dates

76 errors in 300 accounts; 5 of them dangerous (a deadline later than the law allows).

| Cause | Errors |
|---|---|
| wrong article | 24 |
| wrong start event | 14 |
| wrong start date | 4 |
| wrong filing date | 2 |
| event invented | 28 |
| event wrong | 4 |

| Account | Language | Cause | Gold article | Article read | Gold last day | Last day given | Dangerous | Reached the lawyer |
|---|---|---|---|---|---|---|---|---|
| `ph100002` | hi | event invented | 59 | 59 | 2027-08-03 | ask | no | - |
| `ph100008` | ta | wrong start event | 113 | 113 | 2020-02-27 | ask | no | - |
| `ph100018` | en | wrong article | 65 | 54 | 2028-04-03 | ask | no | - |
| `ph100028` | en | wrong article | 113 | 15 | ask | ask | no | - |
| `ph100051` | kn | event invented | 22 | 22 | 2025-02-28 | ask | no | - |
| `ph100092` | hi | wrong start date | 137 | 137 | ask | 2022-12-06 | no | - |
| `ph100098` | en | wrong start event | 52 | 52 | ask | ask | no | - |
| `ph100099` | en | wrong start date | 18 | 18 | 2015-10-13 | 2014-07-07 | no | - |
| `ph100164` | hi | wrong start event | 22 | 22 | 2019-04-18 | ask | no | - |
| `ph100173` | mr | wrong start event | 123 | 123 | 2020-02-24 | 2018-03-03 | no | - |
| `ph100198` | ta | wrong article | 113 | 18 | ask | 2025-02-28 | no | - |
| `ph100212` | en | event invented | 18 | 18 | 2025-02-28 | ask | no | - |
| `ph100215` | en | event invented | 22 | 22 | 2025-07-10 | ask | no | - |
| `ph100254` | te | event invented | 14 | 14 | 2018-01-20 | 2023-01-07 | yes | - |
| `ph100257` | ta | event wrong | 52 | 52 | 2019-11-07 | 2020-11-03 | yes | - |
| `ph100284` | en | event invented | 113 | 113 | 2019-06-06 | ask | no | - |
| `ph100303` | en | wrong start event | 123 | 123 | 2024-12-11 | ask | no | - |
| `ph100367` | en | wrong article | 116(a) | 116(b) | 2017-01-18 | 2016-11-19 | no | - |
| `ph100371` | en | event wrong | 18 | 18 | 2022-11-10 | 2023-07-11 | yes | - |
| `ph100378` | mr | event invented | 137 | 137 | 2027-04-20 | ask | no | - |
| `ph100386` | en | wrong start event | 123 | 123 | 2022-05-30 | ask | no | - |
| `ph100400` | en | event invented | 52 | 52 | 2015-03-03 | ask | no | - |
| `ph100440` | kn | wrong start event | 14 | 14 | 2028-01-25 | ask | no | - |
| `ph100446` | ta | wrong article | 113 | 18 | 2026-02-27 | 2026-01-10 | no | - |
| `ph100454` | en | event invented | 22 | 22 | 2022-07-28 | ask | no | - |
| `ph100455` | mr | wrong article | 137 | 55 | 2025-05-09 | ask | no | - |
| `ph100472` | en | event invented | 22 | 22 | 2023-09-16 | ask | no | - |
| `ph100535` | ta | wrong start event | 54 | 54 | 2026-04-04 | 2025-02-28 | yes | - |
| `ph100536` | en | event invented | 21 | 21 | 2015-04-27 | ask | no | - |
| `ph100553` | en | wrong article | 113 | 55 | 2025-02-28 | ask | no | - |
| `ph100579` | mr | wrong start event | 22 | 22 | 2022-06-15 | ask | no | - |
| `ph100582` | en | wrong start event | 113 | 113 | 2018-07-11 | ask | no | - |
| `ph100630` | en | event invented | 59 | 59 | 2027-02-25 | ask | no | - |
| `ph100635` | en | wrong article | 113 | 18 | 2015-12-14 | ask | no | - |
| `ph100639` | en | event invented | 52 | 52 | ask | ask | no | - |
| `ph100663` | kn | wrong article | 116(a) | 116(b) | 2022-08-12 | 2022-06-13 | no | - |
| `ph100682` | hi | wrong article | 15 | 113 | 2016-03-03 | ask | no | - |
| `ph100688` | ta | event invented | 21 | 21 | 2018-04-04 | 2018-01-15 | no | - |
| `ph100694` | en | event invented | 59 | 59 | 2019-08-21 | ask | no | - |
| `ph100714` | en | event invented | 22 | 22 | 2025-02-28 | ask | no | - |
| `ph100739` | en | wrong start event | 116(a) | 116(a) | ask | ask | no | - |
| `ph100745` | bn | wrong start event | 15 | 15 | 2015-08-17 | ask | no | - |
| `ph100746` | en | wrong article | 113 | 55 | 2019-02-07 | ask | no | - |
| `ph100815` | en | wrong article | 116(a) | 116(b) | 2024-04-29 | 2024-02-28 | no | - |
| `ph100822` | en | wrong article | 15 | 14 | ask | ask | no | - |
| `ph100829` | hi | wrong start event | 113 | 113 | 2023-08-09 | ask | no | - |
| `ph100856` | en | wrong article | 22 | 21 | 2027-05-03 | ask | no | - |
| `ph100861` | en | event wrong | 14 | 14 | 2026-01-05 | ask | no | - |
| `ph100882` | en | event invented | 59 | 59 | 2022-07-28 | ask | no | - |
| `ph100893` | en | wrong article | 116(a) | 116(b) | 2026-08-01 | 2026-06-02 | no | - |
| `ph100936` | en | event invented | 59 | 59 | 2016-07-20 | ask | no | - |
| `ph100983` | en | event invented | 54 | 54 | 2017-12-18 | ask | no | - |
| `ph100994` | en | event invented | 19 | 19 | 2017-09-07 | ask | no | - |
| `ph100997` | en | wrong article | 116(a) | 116(b) | 2020-01-30 | 2019-12-02 | no | - |
| `ph101038` | en | event invented | 18 | 18 | 2028-03-01 | ask | no | - |
| `ph101072` | en | wrong article | 116(a) | 116(b) | 2019-12-10 | 2019-10-11 | no | - |
| `ph101091` | te | wrong filing date | 52 | 52 | 2027-11-08 | ask | no | - |
| `ph101119` | en | event invented | 21 | 21 | 2016-11-01 | ask | no | - |
| `ph101127` | hi | wrong article | 113 | 55 | 2023-07-13 | ask | no | - |
| `ph101128` | en | event invented | 22 | 22 | 2028-03-02 | ask | no | - |
| `ph101198` | en | wrong article | 113 | 55 | 2025-02-28 | ask | no | - |
| `ph101203` | kn | wrong start date | 22 | 22 | 2026-06-02 | 2025-11-24 | no | - |
| `ph101222` | en | wrong start date | 137 | 137 | 2027-12-02 | 2027-12-01 | no | - |
| `ph101263` | te | wrong article | 59 | 54 | 2019-04-10 | ask | no | - |
| `ph101351` | en | event invented | 59 | 59 | 2020-02-03 | ask | no | - |
| `ph101360` | en | wrong article | 113 | 18 | 2025-04-18 | ask | no | - |
| `ph101413` | bn | wrong article | 116(a) | 116(b) | 2026-02-21 | 2025-12-23 | no | - |
| `ph101418` | hi | event invented | 54 | 54 | 2027-12-10 | 2028-08-19 | yes | - |
| `ph101426` | ta | wrong start event | 54 | 54 | 2017-12-06 | 2016-08-26 | no | - |
| `ph101455` | en | wrong filing date | 59 | 59 | 2020-08-14 | 2019-06-06 | no | - |
| `ph101474` | ta | event invented | 52 | 52 | 2025-02-28 | ask | no | - |
| `ph101479` | en | event invented | 59 | 59 | 2019-09-09 | ask | no | - |
| `ph101491` | mr | wrong article | 116(a) | 116(b) | 2024-03-28 | 2024-01-29 | no | - |
| `ph101498` | en | event invented | 22 | 22 | 2027-10-27 | ask | no | - |
| `ph101526` | en | event wrong | 15 | 15 | 2018-04-11 | 2017-09-15 | no | - |
| `ph101531` | en | wrong article | 123 | 54 | 2022-05-30 | ask | no | - |

## 23 accounts written from real judgments

19 errors in 23 accounts; 4 of them dangerous (a deadline later than the law allows).
The grounding guard held 14 answers back for a lawyer, 14 of them wrong, so **5 of the 19 errors reached the lawyer as a deadline**.

| Cause | Errors |
|---|---|
| wrong article | 12 |
| wrong start event | 2 |
| wrong start date | 1 |
| event invented | 3 |
| event wrong | 1 |

| Account | Language | Cause | Gold article | Article read | Gold last day | Last day given | Dangerous | Reached the lawyer |
|---|---|---|---|---|---|---|---|---|
| `R01` | en | wrong article | 59 | 54 | 2012-07-02 | ask | no | no, held |
| `R04` | en | wrong article | 113 | 22 | 2005-05-09 | ask | no | no, held |
| `R05` | en | wrong start date | 137 | 137 | 2017-08-04 | 2025-02-28 | yes | no, held |
| `R07` | en | wrong article | 19 | 21 | 2012-02-25 | 2006-11-01 | no | no, held |
| `R08` | en | wrong start event | 14 | 14 | 2024-07-19 | ask | no | no, held |
| `R09` | en | wrong article | 19 | 113 | 2019-11-18 | 2022-11-04 | yes | no, held |
| `R10` | en | event invented | 19 | 19 | 2023-10-11 | ask | no | no, held |
| `R12` | en | wrong article | 137 | 113 | 2014-07-08 | ask | no | no, held |
| `R13` | en | wrong article | 137 | 113 | 2019-11-01 | ask | no | no, held |
| `R14` | en | wrong article | 137 | 139 | 2014-07-21 | ask | no | no, held |
| `R15` | en | wrong article | 137 | 23 | 2002-12-23 | ask | no | no, held |
| `R16` | en | wrong article | 113 | 18 | 2023-10-30 | 2016-09-12 | no | yes |
| `R19` | en | wrong article | 65 | 59 | 1979-09-05 | 1944-09-18 | no | yes |
| `R20` | en | event invented | 18 | 18 | 2000-06-26 | 2002-01-22 | yes | yes |
| `R21` | en | event invented | 18 | 18 | 2006-06-13 | 2006-06-19 | yes | yes |
| `R22` | en | event wrong | 113 | 113 | 2016-12-02 | 2014-02-24 | no | yes |
| `R23` | en | wrong article | 55 | 54 | 1987-05-20 | ask | no | no, held |
| `R24` | en | wrong start event | 113 | 113 | 2025-01-08 | ask | no | no, held |
| `R25` | en | wrong article | 22 | 52 | 2005-11-29 | ask | no | no, held |
