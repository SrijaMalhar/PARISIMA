# Voiceover script for the second PARISIMA video

Written to be read aloud in about 90 seconds at a normal pace. Ten lines, each one a shot. Read it straight, the way
you would explain it to a lawyer, and leave a small pause at every line break. The subtitles that match it word for
word are in [`script_v2.srt`](script_v2.srt), so they can be dropped into any editor without retyping.

The first video (`assets/parisima_video.mp4`, 78 seconds, no voice) stays as it is. This script is the voiced version,
and it covers the work the first one was cut before: the audit of the gold, the deadline envelope and the error atlas.

**Recording notes.** Phone voice memo is fine. Record in one take if you can; if you stop, stop at a line break, not
inside a line. Say the numbers as words, the way they are written below ("two hundred and one", not "201"), because
that is how they are timed. Keep the room quiet enough that there is no hum behind you.

| # | Time | Say this | On screen |
|---|---|---|---|
| 1 | 0:00 | Every civil case in India has a deadline. File one day late and the court must dismiss it, even if the other side never objects. | The Act, section 3, and a stamp coming down |
| 2 | 0:08 | About five crore cases are pending, and the first question in every new one is the same. Is the clock still running? | The counter running up to five crore |
| 3 | 0:16 | PARISIMA answers it from the client's own words, in seven languages of India. | The demo, an account in Hindi |
| 4 | 0:23 | The whole design is one split. A four billion parameter model only reads. It writes down the facts. A deterministic engine, the Reckoner, counts the days the way the Limitation Act does. | The four-step replay: words, case file, guard, last day |
| 5 | 0:34 | That split is the result. Nine large hosted models made two hundred and one dangerous errors when they computed the date themselves. The same models, on the same cases, made thirty three when they only read and the engine counted. | The 201 to 33 bar chart |
| 6 | 0:46 | Trained with Adaption AutoScientist on nineteen hundred verified rows, the reader goes from zero exact deadlines out of two hundred and ninety nine, to two hundred and ninety eight. | The leaderboard filling in |
| 7 | 0:56 | A grounding guard refuses to give any deadline whose dates are not in the client's words. Across the whole test set, not one error reached the lawyer. | The guard's four checks, one failing |
| 8 | 1:05 | Then we audited ourselves. A second, independent implementation of the Act counted all five thousand and ninety eight gold cases, disagreed with our own engine on seventy one, and we published every one of them. | The 98.61% figure, then the 71 ids |
| 9 | 1:16 | And the deadline envelope gives a lawyer what a single date cannot. Every last day the Act allows, and the condition the case actually turns on. | The envelope, earliest to latest |
| 10 | 1:26 | It runs offline on a laptop, so a privileged account never leaves the office. PARISIMA. The model reads. The law counts. No deadline without the facts. | The logo, then the three links |

Every number said above is in the README and is recomputed from the raw answers by `tools/verify_numbers.py`.
