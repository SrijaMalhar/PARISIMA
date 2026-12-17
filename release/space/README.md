---
title: PARISIMA
emoji: ⚖️
colorFrom: indigo
colorTo: gray
sdk: static
pinned: false
license: apache-2.0
short_description: Limitation deadlines for Indian civil cases
---

# PARISIMA: limitation deadlines for Indian civil cases

Interactive demo of the PARISIMA Reckoner, a deterministic engine for the Limitation Act, 1963. Pick one of 26 real
Supreme Court, Delhi High Court and Delhi trial court cases, or enter your own facts: it shows the last day to file,
the verdict, a timeline and every rule it applied, beside what the court actually decided. The engine reaches the
court's verdict in all 26 and the exact last day in 7 of the 9 judgments that state one; the two it misses, by one
and two days, are shown as they are.

The trained 4B reader that turns a client's account in 7 languages into these facts gets the exact last day right in
99.7% of 299 held-out cases, and 95.7% when quantized to 4 bits and run on a laptop CPU:
[Srija9632/adaption_indian_civil_dispute_extract](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract)
(4-bit build: [parisima-reader-4b-GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF)).
Benchmark: [Srija9632/parisima-bench](https://huggingface.co/datasets/Srija9632/parisima-bench).
Code and every measurement: [github.com/SrijaMalhar/PARISIMA](https://github.com/SrijaMalhar/PARISIMA).

Everything in this page runs in your browser. It is a computation for a lawyer to check, not legal advice.
