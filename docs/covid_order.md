# What each finding rests on: the Supreme Court's order, in its own words

[`results/oracle_diff.md`](../results/oracle_diff.md) and [`results/exhaustive.md`](../results/exhaustive.md) say that
PARISIMA's engine counts the Supreme Court's COVID-19 exclusion wrongly in five named ways. A claim like that should
not rest on one reading. This file sets each finding against the operative directions of the order itself, and against
a High Court that applied them.

## The order

*In Re: Cognizance for Extension of Limitation*, Suo Motu Writ Petition (C) No. 3 of 2020, order of **10.01.2022**
(Hon'ble the Chief Justice N. V. Ramana, Surya Kant and A. S. Bopanna JJ.). Paragraph 5 gives four directions. The
three that matter here, in the order's own words where quoted:

- **(I)** "the period from 15.03.2020 till 28.02.2022 shall stand excluded for the purposes of limitation", under any
  general or special law, in all judicial and quasi-judicial proceedings.
- **(II)** The balance period of limitation remaining as on 03.10.2021, if any, becomes available with effect from
  01.03.2022.
- **(III)** Where the limitation would have expired during 15.03.2020 to 28.02.2022, then notwithstanding the actual
  balance remaining, "all persons shall have a limitation period of 90 days from 01.03.2022"; and where the actual
  balance remaining from 01.03.2022 is **greater** than 90 days, that longer period applies.

PARISIMA's assumption **A6** counts the balance from 15.03.2020 rather than from 03.10.2021. Under direction (I) those
are the same number: no limitation ran between those two dates, because the whole stretch is excluded, so the balance
on 03.10.2021 is the balance on 15.03.2020. (The 10.01.2022 order exists because the order of 23.09.2021 had restarted
limitation on 03.10.2021 and the third wave intervened.)

## Each finding, against the direction it rests on

| Finding | The words it rests on |
|---|---|
| **A day excluded twice** — certified-copy time or time in the wrong court that falls inside the window is excluded again on top of the window | (I): those days "stand excluded for the purposes of limitation". A day that does not count cannot be made not to count a second time. The Delhi High Court put it as plainly as the order: "the entire period of limitation between 15th March, 2020 and 28th February, 2022, is to be clearly excluded" (*Dr. Reddys Laboratories Ltd. v. Controller General of Patents, Designs and Trade Marks*, 21.03.2022, Prathiba M. Singh J., para 12) |
| **The floor never re-applied** — an exclusion pushes expiry inside the window and the engine stops there | (III): the test is whether "the limitation would have expired during" the window. It is a test on the expiry date *after* every exclusion the Act allows, not before, so the floor has to be asked again once an exclusion has moved the date |
| **The floor taken before the exclusion** — the 90 days are taken first and the excluded days added on top | (III): the order gives the **greater** of 90 days and the actual balance from 01.03.2022. "Greater of" is not "sum of". An exclusion belongs inside the balance; adding it to the floor pays it twice |
| **The window's own last days treated as inside it** — a decree dated 28.02.2022 draws the 90-day floor | (III) again: limitation on such a decree begins on 01.03.2022 and expires well after 28.02.2022, so it never "would have expired during" the window and the floor has nothing to bite on |
| **A stretch outside the run, added in full** — an s.14 exclusion that ended before time began | Not the order but s.14(1) itself: what is excluded is "the time during which the plaintiff has been prosecuting" another proceeding, and only time that was running inside the period can be taken out of it |

## The one place PARISIMA is a day short, and why no client sees it

The engine's floor is `01.03.2022 + 89 days = 29.05.2022`. Read with s.12(1), which the engine applies everywhere else
(assumption A1), ninety days *from* 01.03.2022 is 30.05.2022, and that is the date the Delhi High Court reached in
*Dr. Reddys Laboratories* when it extended time to 30 May 2022 under direction (III).

The off-by-one never reaches a client. 29.05.2022 is a Sunday, so s.4 carries every floor case to the Monday,
30.05.2022, which is the court's own date. That is why every "floor" case in
[`results/exhaustive.md`](../results/exhaustive.md) and [`results/oracle_diff.md`](../results/oracle_diff.md) ends on
30.05.2022: the Oracle and the Reckoner both compute 29.05.2022 as the floor, and s.4 fixes it in both. It is recorded
here because a latent error is still an error, and because the next version should compute the floor as ninety days
with the first day excluded, like every other period in the Act.

## Sources

- The order: <https://www.livelaw.in/pdf_upload/31-in-re-cognizance-for-extension-of-limitation-10-jan-2022-411318.pdf>
  (also <https://indiankanoon.org/doc/83088694/>)
- *Dr. Reddys Laboratories Ltd. v. Controller General of Patents, Designs and Trade Marks*, Delhi High Court,
  21.03.2022: <https://www.livelaw.in/pdf_upload/232-dr-reddys-laboratories-ltd-v-controller-general-of-patents-designs-and-trademarks-21-mar-2022-413230.pdf>
- The Limitation Act, 1963, ss. 4, 6, 8, 12, 14, 18, 19 and the Schedule, as used throughout this repository.

Nothing here is legal advice.
