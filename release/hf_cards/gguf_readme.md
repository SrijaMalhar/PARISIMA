---
license: apache-2.0
base_model: Srija9632/adaption_indian_civil_dispute_extract
tags: [gguf, llama.cpp, ollama, legal, india, limitation-act, offline, parisima]
language: [en, hi, mr, ta, te, kn, bn]
---
<div align="center">
<img src="https://raw.githubusercontent.com/SrijaMalhar/PARISIMA/main/assets/avadhi.svg" width="100" alt="Avadhi, the PARISIMA mascot" />

# PARISIMA reader 4B, GGUF (offline)

[Live demo](https://srijamalhar.github.io/PARISIMA/) · [GitHub](https://github.com/SrijaMalhar/PARISIMA) · [Model](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) · [PARISIMA-Bench](https://huggingface.co/datasets/Srija9632/parisima-bench)
</div>

A quantized build of the **recommended PARISIMA reader**, [Srija9632/adaption_indian_civil_dispute_extract](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract) (Qwen3.5-4B LoRA, 1,927 verified rows). It turns a client's account of an Indian civil dispute (English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali) into a case-file JSON. The deadline itself is computed by the deterministic Reckoner (`reckoner.py`), after the grounding guard (`guard.py`) checks the case file against the account. Everything runs on your own computer, so a client's privileged account never leaves it.

| File | Size | SHA-256 |
|---|---|---|
| `parisima-reader-4b-Q4_K_M.gguf` | 2.74 GB | `5d660268949dd4a17725a7a322f884c27efacdc503aab7deb85afbb6455f31ac` |
| `parisima-reader-4b-Q8_0.gguf` | 4.48 GB | `87461cb8593b5d849f73b79f956e0f0f4b58251eaed1c9281fea6da0d7d3289c` |

Built from the released adapter with `offline/merge_adapter.py` (LoRA attached to 128 layers, 0 in the vision tower), llama.cpp `convert_hf_to_gguf.py --no-mtp` and `llama-quantize`, llama.cpp commit `21c8a8b9`. The earlier build from the first reader (1,390 rows) is kept at tag [`v1-reader-1390`](https://huggingface.co/Srija9632/parisima-reader-4b-GGUF/tree/v1-reader-1390).

## Results of this file, on a 4-thread CPU with no GPU

<!-- GGUF:START -->
| Test | Q4_K_M on a CPU | Full-precision model |
|---|---|---|
| PARISIMA-Bench, 299 held-out accounts in 7 languages: exact last day | **95.7%** (286 of 299, 95% interval 92.7 to 97.4) | 99.7% (298 of 299) |
| Same 299 with the grounding guard: deadlines given, and how many right | 245 given, **all 245 right**, 0 later than the law | 258 given, all 258 right |
| Same 299: answers with a later last day than the law (before the guard) | 7, all held back by the guard | 0 |
| 23 accounts written from real Supreme Court and Delhi court judgments: verdict agrees with the court | 10 of 23 | 8 of 23 |
| Same 23: exact last day | 8 of 23 | 4 of 23 |
| Seconds per account, 4 CPU threads | about 16 | |

Quantizing to 4 bits costs about 4 points on the benchmark, and the guard keeps every one of those errors from reaching a lawyer. On the 23 real accounts the two differ by a few cases either way, within the noise of so few accounts, not a sign that 4 bits are better. Every answer: [results/gguf](https://github.com/SrijaMalhar/PARISIMA/tree/main/results/gguf) and [results/real_judgments.md](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/real_judgments.md).
<!-- GGUF:END -->

Every answer and the scorer: [`results/real_judgments.md`](https://github.com/SrijaMalhar/PARISIMA/blob/main/results/real_judgments.md), [`eval/gguf_eval.py`](https://github.com/SrijaMalhar/PARISIMA/blob/main/eval/gguf_eval.py).

## Run it

```bash
llama-server -m parisima-reader-4b-Q4_K_M.gguf -c 4096 --port 8080
python parisima_offline.py --file account.txt --note
# or: ollama create parisima -f Modelfile && python parisima_offline.py --backend ollama --model parisima --file account.txt
```

`parisima_offline.py` needs only the Python standard library and the files in this repo. The output is a computation for a lawyer to check, not legal advice.

Licence: Apache-2.0, the same as the base model. Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption.
