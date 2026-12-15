---
title: PARISIMA live
emoji: ⚖️
colorFrom: indigo
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
license: apache-2.0
short_description: Indian limitation deadlines from a client's own words
---

# PARISIMA live

Paste a client's account of a civil dispute in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. The trained
PARISIMA reader (Qwen3.5-4B, quantized to 4 bits, running on this Space's CPU with llama.cpp) turns it into a case file.
The grounding guard checks every date and the appeal court against the account. Only then does the Reckoner, a
deterministic engine for the Limitation Act, 1963, compute the last day to file, and a limitation note is written.

- Model: the recommended reader, [Srija9632/adaption_indian_civil_dispute_extract](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) (1,927 verified rows, 99.7% exact last day on PARISIMA-Bench), as the 4-bit build in [Srija9632/parisima-reader-4b-GGUF](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF)
- Strong on accounts like its training data, much weaker on long real-world prose (8 of 23 verdicts on accounts from real judgments). The guard holds back any deadline it cannot ground, and says so.
- Code: [GitHub](https://github.com/SrijaMalhar/PARISIMA)
- No GPU: a free 2-core CPU, so one account takes about a minute. Requests are handled one at a time.
- Accounts are processed in memory and not stored. This is a public demo: for real client matters, run the same model offline on your own computer.

A computation for a lawyer to check, not legal advice.
