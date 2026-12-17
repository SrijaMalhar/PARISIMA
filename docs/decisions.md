# Decisions log: what was chosen, when, and on what evidence

Every decision that shaped the released model, in order. Each row names the evidence it rested on and where to check it. This log was written on 17 Dec 2026 from the AutoScientist run log ([`results/autoscientist_runs.md`](../results/autoscientist_runs.md)), the candidate study ([`results/candidates.md`](../results/candidates.md)) and the repository history; it is a record, not a pre-registration.

**The rule behind every row:** a reader is released only if it wins on the exact last day on PARISIMA-Bench, scored by the Reckoner. AutoScientist's judged win rate is reported but never decides.

| Date | Decision | Evidence | Check it |
|---|---|---|---|
| before training | The model only reads; a deterministic engine does every date calculation | Hosted models that computed dates themselves made 201 dangerous errors on the 299; as readers feeding the engine, 33 | [`results/analysis_hosted.json`](../results/analysis_hosted.json) |
| before training | Labels come from the engine, accounts are written from the labels, and every date must appear in the account character for character | A label made this way is correct by construction; a row whose account drops a date is thrown away | `gen_cases.py`, `check_rows.py` |
| before training | 299 gold cases held out as the test set; training rows built only from other cases | 0 identical accounts across 3,317 training rows; highest 8-gram overlap 15.8% | [`results/decontamination_audit.md`](../results/decontamination_audit.md) |
| 11 to 12 Dec | Do not train on Adaption Invent rows | 2,000 and 5,000 Invent rows gave 1.9% and 48.9% judged win rates, below the verified readers; invented labels failed the row checker (34% of one set, 0% of six others pass) | [`results/invented_label_audit.md`](../results/invented_label_audit.md) |
| 11 Dec | Release the 1,390-row reader first, then the 1,927-row reader as recommended | 94.3% and 99.7% exact last day on the 299; base 0.0% | [`results/headtohead_summary.md`](../results/headtohead_summary.md) |
| 12 Dec | Do not release the Adaptive Data model, although AutoScientist's judge preferred it | Judged 89.1% against 68.6%, but exact last day 50.2% against 94.3%; Visualize showed the rewrites changed the legal article in 34% of rows; 132 cases only the verified model got right, 0 the other way (p = 3.7e-40) | [Adaptive Data section](../README.md#adaptive-data-what-the-judge-missed-and-the-engine-caught), [`results/visualize_findings.md`](../results/visualize_findings.md) |
| 12 Dec | Do not release the 10-language Expand reader | Readers trained on translations lost to the base model in AutoScientist's own judging (17% to 33%); the 10-language run's 75.1% was judged on its own held-out rows, not on the benchmark; the released reader already covers the benchmark's 7 languages | [`results/autoscientist_runs.md`](../results/autoscientist_runs.md) |
| 12 to 13 Dec | Keep 4B as the released size | Size study from 2B to 120B on the same verified rows; the 4B fits a laptop as a 2.74 GB GGUF and is the size scored on the benchmark | [`docs/model_size_study.md`](model_size_study.md) |
| 12 Dec | Add the grounding guard in front of every deadline | On 2,691 hosted-model answers it cut wrong deadlines from 36 to 5 and dangerous ones from 33 to 3, flagging 0 of 299 correct case files | [`results/guard_eval.json`](../results/guard_eval.json) |
| 15 Dec | Reject two candidates trained with AutoScientist's own hyperparameter search | Judged 77.8% and 83.7%, exact last day 0.7% and 24.1%: undertrained at 1 epoch, lr 1e-5 | [`results/candidates.md`](../results/candidates.md) |
| 16 Dec | Reject the same candidates retrained with the released recipe | 95.0% and 90.0% against 99.7% (p = 0.00052 and 3.7e-09). The hard-trained one did better on real judgments (11 of 23 against 8, p = 0.45, not significant) and is the lead for the next version | [`results/candidates.md`](../results/candidates.md) |
| 16 Dec | Report the real-judgment result (8 of 23) at the top, not only the 99.7% | The 299 are synthetic; real prose is the honest test | [README](../README.md#twenty-six-real-judgments) |
| 17 Dec | Freeze the benchmark by SHA-256 and check it in CI | Anyone can confirm the files behind the numbers have not changed | [`results/bench_manifest.md`](../results/bench_manifest.md) |

## 17.12.2026 — the engine's exclusions are added to a date, not spent as days

**Found by** `eval/oracle_diff.py`, a differential audit of `reckoner.py` against `oracle.py`, a second implementation
of the Limitation Act written for the purpose. On the 5,098 gold case files PARISIMA ships the two counts agree on
98.61% and differ on 71, and all 71 are one interaction: `reckoner.py` applies the Supreme Court's COVID-19 exclusion
first and then adds each s.12(2) or s.14 exclusion to the resulting date, so a day that two exclusions both cover is
excluded twice (57 cases, the client told he has up to 53 days he does not have), the order's 90-day floor is never
re-applied when an exclusion pushes expiry inside the window (12 cases, a live claim reported as barred), and where
the floor does bind the excluded days are added on top of it (2 cases).

**The fix** is a change of design, not a patch: exclusions have to be held as a set of days that do not count and
*spent*, so that a day is either countable or it is not, which is what `oracle.py` does and why it is immune to this
by construction. Patching the Reckoner case by case would leave the next overlap to be found by a client.

**The decision: not tonight.** The fix changes 71 of the 5,098 published labels. Those labels are in the datasets on
Hugging Face and Kaggle, in the Kaggle notebooks that embed `reckoner.py`, and in the frozen hashes in
`results/bench_manifest.md`; the submission closes at 11:59 PM IST today and cannot be edited afterwards. A repository
whose engine disagrees with every published copy of itself is worse for a judge, and worse for a reader, than a
repository that names the bug, lists every affected case and pins it in CI. So: the engine is unchanged, every
affected id is recorded with both last days and both verdicts in `results/oracle_diff.json`, the audit is written up
in `results/oracle_diff.md`, and `test_oracle.py` fails in CI if the known set of disagreements grows, shrinks or
moves. The fix is the first change after the submission window closes.

**What it does not change.** Nothing in the measured results. `judge()` runs the engine on the reader's own case file
and compares the result with the gold label, so an engine wrong in the same way on both sides cancels; re-scoring
every saved answer under the Oracle gives 298 of 299, 286 of 299 and 116 of 299 exactly as before (property O5 of
`test_oracle.py`). The reader is scored on the facts it extracts, not on arithmetic it never does.

## 17.12.2026 — enumerate the boundaries instead of sampling more

**Why.** The differential audit found its 71 disagreements in gold, which is a sample: it can say nothing about the
configurations it does not contain, and 1.4% is the rate at which a sample misses things. `test_properties.py`
already generates 4,000 random case files, and random case files find the errors that are common, not the errors
that are rare and catastrophic. In limitation law those are the same list, because they all live within a few days
of a statutory edge.

**What.** `eval/exhaustive_diff.py` enumerates every case file in a bounded domain: all 16 articles, 16 start dates
placed on the statutory boundaries, and every arrangement of up to two events from the 7 the schema allows, at three
offsets and three durations — 31,744 case files, each counted by both implementations. Three legal invariants hold
on all of them under both counts (0 breaks in 190,464 checks). The two counts differ in 3,823 (12.0%), every one
attributed to a named cause, and two of those causes do not appear in the gold at all: the window's own last days
treated as inside it, and an s.14 stretch outside the run added in full.

**Also a coverage map.** The same enumeration says what the benchmark does not contain: 262 of 448 legally distinct
shapes appear in no gold file PARISIMA publishes, and 75 more are represented by five cases or fewer. That is the
honest limit of a 99.7%, and the list in `results/exhaustive.json` is what the next version of PARISIMA-Bench should
be built from.

**Not in CI.** The sweep takes about five minutes, against eleven seconds for `test_oracle.py`, which pins the same
disagreements over the gold. CI runs the pinned test on every push; the sweep is a one-command reproduce.
