# Where the strongest entries were ahead, and what PARISIMA did about each

Written 13 Dec 2026 from `docs/judging_analysis.md` (the field as of 12 Dec) and a fresh look at what the leading public entries show. The rule for every row: close the gap with evidence a judge can open, not with a claim.

**Where row 1 actually landed.** The GPU head-to-head did run in the end, so `results/cpu_headtohead.json` was never
written: the 299-case comparison with its exact McNemar test is in [`results/headtohead_results.json`](../results/headtohead_results.json)
and [`results/headtohead_summary.md`](../results/headtohead_summary.md), and the CPU side of it, base against trained as
4-bit GGUF builds, is in [`results/offline_results.json`](../results/offline_results.json),
[`results/gguf/`](../results/gguf) and [`results/offline_vs_hosted.md`](../results/offline_vs_hosted.md).
`eval/cpu_headtohead.py` and `eval/cpu_merge.py` are kept because they are what the CPU runs were scored with.

| # | Where others were ahead | Who | What PARISIMA does now | Evidence |
|---|---|---|---|---|
| 1 | **Base vs adapted on a held-out set, with a significance test.** Readback-Guard reports McNemar p < 1e-33 and Wilson intervals. PARISIMA's GPU head-to-head never got a GPU. | Rohit (Readback-Guard), Padmini | Moved the head-to-head to CPUs, where Kaggle has no queue: base Qwen3.5-4B and the trained reader, both 4-bit GGUF, all 299 cases, four notebooks in parallel. `eval/cpu_merge.py` gives an exact McNemar test, Wilson intervals overall and per language, dangerous errors and the guard's effect, and compares with the best hosted model case by case. | `eval/cpu_headtohead.py`, `eval/cpu_merge.py`, `eval/kaggle_cpu/`, `results/cpu_headtohead.json` when the runs finish |
| 2 | **A real-world test set.** Readback-Guard uses real ATCO2 recordings; Padmini has 26 real claims. | Rohit, Padmini | The engine matches 26 of 26 real Supreme Court and Delhi court verdicts. The 23 client accounts written from those judgments are a test file the model runs on (`data/real_accounts.jsonl`), so the whole chain, not only the engine, is tested on real cases. | `data/real_accounts.jsonl`, `--cases` in `eval/cpu_headtohead.py` |
| 3 | **A decontamination audit.** Signoff-4B audits its benchmarks; PARISIMA had checked 200 of 3,317 rows. | Srajan (Signoff-4B) | Every published training row checked: 0 identical accounts, highest 8-gram overlap 15.8%, no row above 20%. | `results/decontamination_audit.md` |
| 4 | **Intervals per language.** English is 129 of 299 cases; each Indian language has 24 to 40. | (risk flagged on ourselves) | Per-language Wilson intervals are reported next to every per-language number, so no language is claimed beyond what its sample shows. | `eval/cpu_merge.py` |
| 5 | **A public notebook a stranger can run.** | Readback-Guard, Padmini | Every number has one command (`README.md`, Reproduce), CI runs the engine, properties, guard and checker on every push, and the live demo runs the real engine in a browser. | GitHub Actions, https://srijamalhar.github.io/PARISIMA/ |
| 6 | **Use of Adaption beyond AutoScientist.** Most entries show one win rate. | most of the field | Forge read the Limitation Act PDF itself into training data under a Blueprint; Expand translated verified rows into 8 Indian languages and grew the set to 20,000; Visualize caught Adaptive Data changing the law in 34% of rows; every Invent label was audited (34% and 0% pass) and rejected where it failed. | `docs/model_size_study.md`, `results/invented_label_audit.md`, `results/visualize_findings.md` |

## What PARISIMA has that no other entry has

- The answer is **computed by law**, not guessed: 26 of 26 real verdicts, 12 of 12 legal properties on 4,000 random cases, Python and JavaScript engines agreeing on 3,011 of 3,011.
- A **safety metric**, dangerous errors, and a **grounding guard** that cut wrong deadlines from hosted models from 36 to 5 without flagging any correct file, and let 0 wrong deadlines through from the offline 4B model.
- **Runs offline** on a laptop CPU, 2.74 GB, so a privileged account never leaves the lawyer's machine; 95.9% exact last day on 49 cases there.
- A **9-model baseline in two modes** on the same 299 cases, with every answer published.

## What is still open

- The CPU head-to-head numbers (running).
- No practising lawyer has rated the limitation notes yet. `docs/lawyer_review_sheet.md` is ready for one; even 20 ratings would change the real-world evidence.
