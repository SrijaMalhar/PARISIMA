# PARISIMA offline

A client's account of a dispute is privileged. Sending it to a hosted model sends it to a third party.
PARISIMA can run entirely on a lawyer's own laptop: the trained reader as one GGUF file in llama.cpp or Ollama,
and the Reckoner as plain Python. Nothing leaves the machine.

| File | What it is |
|---|---|
| `parisima_offline_gguf_kaggle.ipynb` | Kaggle notebook: merges the LoRA into Qwen3.5-4B, converts to GGUF, quantizes to Q8_0 and Q4_K_M, and scores the quantized files on the CPU against the full-precision model on 49 fixed cases (7 per language). It also runs `llama-bench` and writes a ready-to-use bundle. |
| `merge_adapter.py` | Merges the adapter. Refuses to save unless the LoRA attached, has non-zero weights and changed a base weight. |
| `parisima_offline.py` | The command a lawyer runs. Sends the exact training prompt to a local llama.cpp or Ollama server, parses the case file, runs the Reckoner. Standard library only. |
| `Modelfile` | Ollama recipe. |
| `tests/` | Pipeline tests that run without a GPU (below). |

## Run it on a laptop

```bash
llama-server -m parisima-reader-4b-Q4_K_M.gguf -c 4096 --port 8080
python offline/parisima_offline.py --file account.txt
python offline/parisima_offline.py --file account.txt --holidays court_holidays.txt   # Section 4: court closed on the last day
```

With Ollama: `ollama create parisima -f offline/Modelfile`, then add `--backend ollama --model parisima` (Ollama only accepts lowercase model names, so this one name stays lowercase).

## How the pipeline was checked before spending GPU time

The 4B model cannot be downloaded in the build environment, so the pipeline was proven on a tiny random model with the exact
Qwen3.5 architecture (hybrid linear and full attention, gated `q_proj`, vision tower, the same LoRA target modules):

| Check | Result |
|---|---|
| Merged weights reproduce the unmerged LoRA | max logit difference 5.6e-6 (float32); the LoRA really changes the output (max difference from base 2.14) |
| llama.cpp's real Qwen3.5 converter on the merged checkpoint | converts; `--no-mtp` needed for correct metadata (without it the GGUF declares a fifth layer that has no tensors) |
| llama.cpp inference vs transformers, float32 GGUF | identical greedy tokens, 12 of 12 |
| Q8_0 and Q4_K_M quantization | both run; on a tiny random model they drift after 2 tokens, which says nothing about the real model, so the notebook measures that on real cases |
| `parisima_offline.py` against a stand-in server | 14 of 14 runs give the gold verdict and last day, through both the llama.cpp and Ollama paths, with the exact training prompt |

Reproduce: `pip install torch transformers peft gguf`, clone and build llama.cpp, set `LLAMA_CPP=/path/to/llama.cpp`, then in `offline/tests/`
run `make_tiny.py`, `../merge_adapter.py --base tiny_base --adapter tiny_adapter --out tiny_merged --dtype float32`, `check_merge.py`,
`convert_tiny.py tiny_merged --outtype f32 --no-mtp --outfile tiny-f32.gguf`, `cmp_llama.py tiny-f32.gguf`, and `test_offline_cli.py`.

The output is a computation for a lawyer to check, not legal advice.
