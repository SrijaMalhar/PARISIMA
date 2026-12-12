Baseline: 9 Adaption-hosted models on the 299-case PARISIMA test set (P.benchSet), scored 12 Dec 2026 06:05 IST.
Modes: direct = model computes article, last day and verdict itself; reader = model extracts the case-file JSON, the Reckoner computes.
Percentages are over all 299 cases; a call that failed (502, timeout, empty) counts as wrong. last_day_of_completed is over finished calls only.
Label mix (checked 12 Dec against data/gold_cases_3000.jsonl): 88 in_time, 61 late, 61 open, 51 expired, 38 ask. open/expired = nothing filed yet, judged on the day the client speaks. Always guessing the most common verdict (in_time) scores 29.4%. last_day (the exact date) is the headline metric because a right verdict can come from a wrong date.
Correction: an earlier version of this note said "201 in_time, 61 late, 38 ask" and a 67.2% always-in_time baseline. That was a counting error; the numbers above are right.
Test ids: data/test_ids_299.json (every third case from pj00000 to pj00897, except pj00477).
Total baseline inference cost: about $24.98.
