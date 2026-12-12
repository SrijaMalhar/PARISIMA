"""Builds offline/parisima_offline_gguf_kaggle.ipynb: merge the PARISIMA LoRA into Qwen3.5-4B, convert to GGUF,
quantize, and measure accuracy and CPU speed of the quantized files against the full-precision model.

Run:  python3 offline/build_offline_notebook.py
"""
import base64, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "offline/parisima_offline_gguf_kaggle.ipynb"
test_jsonl = (ROOT / "data/test_299.jsonl").read_text(encoding="utf-8")
assert len(test_jsonl.strip().splitlines()) == 299
B64 = base64.b64encode(gzip.compress(test_jsonl.encode("utf-8"), 9)).decode()
READER = (ROOT / "prompts.py").read_text().split('READER_INSTRUCTIONS = """')[1].split('"""')[0]

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA offline: the limitation reader on a laptop CPU, with no internet

A client's account of a dispute is privileged and confidential. Sending it to a hosted model means sending it to a third party.
This notebook turns the trained PARISIMA reader into a single **GGUF** file that runs in **llama.cpp** or **Ollama** on an ordinary
laptop, so the account never leaves the lawyer's machine. The Reckoner that computes the deadline is already plain Python.

**What it does**
1. Merges the LoRA adapter into Qwen3.5-4B (with checks that the LoRA really attached and changed the weights).
2. Converts the merged model to GGUF with llama.cpp and quantizes it to **Q8_0** and **Q4_K_M**.
3. Runs the full-precision model (GPU) and the quantized files (CPU only) on the same stratified test cases and scores them with the
   same Reckoner and scorer as the main head-to-head notebook.
4. Measures CPU speed with `llama-bench` and reports what quantization costs, if anything.
5. Writes a ready-to-use bundle (GGUF, Ollama Modelfile, offline CLI, model card) to the notebook output. Uploading to Hugging Face is optional.

**Settings:** GPU T4 (only for the full-precision reference) and Internet on. The quantized files are evaluated on the CPU on purpose:
that is how they will run on a laptop. Expect about 60 to 90 minutes in total, most of it CPU inference.""")

code("""# ---- settings ----
ADAPTER = "Srija9632/adaption_indian_civil_case_extraction"   # PARISIMA reader, 1,390 verified rows
BASE = "Qwen/Qwen3.5-4B"
QUANTS = ["Q4_K_M", "Q8_0"]          # Q4_K_M is the laptop file; Q8_0 is the near-lossless one
EVAL_QUANTS = ["Q4_K_M"]             # quantized files to score on the CPU (add "Q8_0" if you have time)
N_PER_LANG = 7                       # 7 cases per language x 7 languages = 49 cases, stratified and fixed
UPLOAD_TO_HF = True                  # uploads the bundle to HF_REPO if the Kaggle secret HF_TOKEN exists; skipped otherwise
HF_REPO = "Srija9632/parisima-reader-4b-GGUF"
NAME = "parisima-reader-4b\"""")

code("""import os, shutil, subprocess, sys
def free_gb(p):
    return shutil.disk_usage(p).free / 1e9
cands = [p for p in ("/kaggle/tmp", "/tmp") if os.path.isdir(p)]
WORK = max(cands, key=free_gb) + "/parisima"
OUTDIR = "/kaggle/working" if os.path.isdir("/kaggle/working") else os.path.abspath("out")
os.makedirs(WORK, exist_ok=True); os.makedirs(OUTDIR, exist_ok=True)
print("work dir", WORK, f"({free_gb(WORK):.0f} GB free) | output dir", OUTDIR, f"({free_gb(OUTDIR):.0f} GB free) | CPUs", os.cpu_count())
assert free_gb(WORK) > 22, "Need about 22 GB of scratch space for the merged model and the bf16 GGUF"
""")

code("""%%bash
set -e
pip -q install -U transformers peft accelerate sentencepiece
cd /tmp && rm -rf llama.cpp && git clone -q --depth 1 https://github.com/ggml-org/llama.cpp.git
pip -q install /tmp/llama.cpp/gguf-py
cd /tmp/llama.cpp && git log -1 --format='llama.cpp %h %cd'
# CPU-only build on purpose: the quantized model is judged the way a laptop would run it.
cmake -S . -B build -DGGML_CUDA=OFF -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > /tmp/cmake.log
cmake --build build --target llama-quantize llama-server llama-bench -j $(nproc) > /tmp/build.log
ls build/bin | grep -E 'llama-(quantize|server|bench)$'""")

code("%%writefile reckoner.py\n" + (ROOT / "reckoner.py").read_text())
code("%%writefile score.py\n" + (ROOT / "eval/score.py").read_text())
code("%%writefile analyze.py\n" + (ROOT / "eval/analyze.py").read_text())
code("%%writefile merge_adapter.py\n" + (ROOT / "offline/merge_adapter.py").read_text())
code("%%writefile guard.py\n" + (ROOT / "guard.py").read_text())
code("%%writefile note.py\n" + (ROOT / "note.py").read_text())
code("%%writefile parisima_offline.py\n" + (ROOT / "offline/parisima_offline.py").read_text().replace(
    'ROOT = Path(__file__).resolve().parent.parent', 'ROOT = Path(__file__).resolve().parent'))
code("%%writefile Modelfile\n" + (ROOT / "offline/Modelfile").read_text())
code("import base64, gzip\nB64 = " + json.dumps(B64) + "\nopen('test_299.jsonl', 'wb').write(gzip.decompress(base64.b64decode(B64)))\n"
     "open('prompts.py', 'w').write('READER_INSTRUCTIONS = \"\"\"' + " + json.dumps(READER) + " + '\"\"\"\\n')\nprint('test cases and prompt written')")

md("## 1. Merge the adapter into the base model")
code("""!python merge_adapter.py --base {BASE} --adapter {ADAPTER} --out {WORK}/merged --dtype bfloat16
!ls -la {WORK}/merged | head -30""")

md("## 2. The fixed evaluation set: 7 cases per language")
code("""import json
from collections import Counter, defaultdict
from score import score_reader, summarise, parse_json
from analyze import analyse
from reckoner import reckon
allrows = [json.loads(l) for l in open("test_299.jsonl", encoding="utf-8")]
by_lang = defaultdict(list)
for r in allrows:
    by_lang[r["lang"]].append(r)
rows = [r for lang in sorted(by_lang) for r in sorted(by_lang[lang], key=lambda r: r["id"])[:N_PER_LANG]]
lab = lambda r: "ask" if r["label"]["status"] == "ask" else r["label"]["verdict"]
print(len(rows), "cases |", dict(Counter(r["lang"] for r in rows)), "|", dict(Counter(lab(r) for r in rows)))
assert summarise([score_reader(json.dumps(r["case"]), r["case"], r["label"]) for r in rows])["last_day"] == 100.0
READER_INSTRUCTIONS = open("prompts.py").read().split('\"\"\"')[1]
def prompt_of(story):
    return READER_INSTRUCTIONS + "\\n\\nClient's account:\\n" + story
def chat_prompt(text):
    return "<|im_start|>user\\n" + text.strip() + "<|im_end|>\\n<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n"
RESULTS = {}
def evaluate(name, texts, seconds):
    res = [score_reader(t, r["case"], r["label"]) for t, r in zip(texts, rows)]
    s = summarise(res)
    a = analyse("reader", texts, rows)
    s.update(dangerous_errors=a["dangerous_errors"], invented_deadline_on_ask=a["invented_deadline_on_ask_cases"],
             seconds_per_case=round(seconds / len(rows), 2))
    from guard import check   # what a client would actually be told: deadlines that pass the grounding guard
    given = right = 0
    for t, r in zip(texts, rows):
        o = parse_json(t)
        if o is None:
            continue
        try:
            rk = reckon(o).to_dict()
        except Exception:
            continue
        if rk["status"] == "decided" and check(o, r["story"])["ok"]:
            given += 1
            right += r["label"]["status"] != "ask" and rk["last_day"] == r["label"]["last_day"]
    s.update(deadlines_given_after_guard=given, right_when_given_after_guard=round(100 * right / max(1, given), 1))
    RESULTS[name] = {"summary": s, "texts": texts, "per_case": [x["last_day"] for x in res]}
    print(f"{name}: exact last day {s['last_day']}% | json {s['json']}% | article {s['article']}% | dangerous errors {s['dangerous_errors']} | {s['seconds_per_case']} s/case")""")

md("## 3. Full-precision reference (GPU)\nThe chat format is written out by hand, exactly as `apply_chat_template(..., enable_thinking=False)` renders it, so the GPU and CPU runs see byte-identical prompts.")
code("""import time, torch, transformers
if torch.cuda.is_available():
    tok = transformers.AutoTokenizer.from_pretrained(f"{WORK}/merged")
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    ref = tok.apply_chat_template([{"role": "user", "content": prompt_of(rows[0]["story"])}], tokenize=False,
                                  add_generation_prompt=True, enable_thinking=False)
    assert ref == chat_prompt(prompt_of(rows[0]["story"])), "hand-written chat format differs from the tokenizer's template"
    Cls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
    def load(dtype):
        return Cls.from_pretrained(f"{WORK}/merged", dtype=dtype, device_map="auto").eval()
    @torch.no_grad()
    def gen(model, idx):
        enc = tok([chat_prompt(prompt_of(rows[i]["story"])) for i in idx], return_tensors="pt", padding=True).to(model.device)
        out = model.generate(**enc, max_new_tokens=512, do_sample=False, pad_token_id=tok.pad_token_id)
        return tok.batch_decode(out[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    m = load(dtype)
    if dtype == torch.float16 and not any("{" in t for t in gen(m, [0, 1])):
        print("fp16 output looks broken, using float32"); del m; torch.cuda.empty_cache(); dtype = torch.float32; m = load(dtype)
    t0 = time.time(); texts = []
    for k in range(0, len(rows), 8):
        texts += gen(m, list(range(k, min(k + 8, len(rows)))))
    evaluate(f"full precision ({str(dtype).split('.')[-1]}, GPU)", texts, time.time() - t0)
    del m; torch.cuda.empty_cache()
else:
    print("No GPU: skipping the full-precision reference (the quantized runs below still work).")""")

md("## 4. Convert to GGUF and quantize\n`--no-mtp` keeps the file honest: transformers does not load Qwen3.5's multi-token-prediction head, so the merged checkpoint has none, but its config still says one layer. Without the flag the GGUF declares 33 layers with no tensors for the last one. llama.cpp tolerates that (tested), but the metadata is wrong and stricter runtimes may refuse the file.")
code("""import hashlib, glob
bf16 = f"{WORK}/{NAME}-bf16.gguf"
!python /tmp/llama.cpp/convert_hf_to_gguf.py {WORK}/merged --outtype bf16 --no-mtp --outfile {bf16}
for q in QUANTS:
    !/tmp/llama.cpp/build/bin/llama-quantize {bf16} {OUTDIR}/{NAME}-{q}.gguf {q} > /tmp/quant_{q}.log 2>&1 && tail -2 /tmp/quant_{q}.log
def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""):
            h.update(b)
    return h.hexdigest()
FILES = {q: {"path": f"{OUTDIR}/{NAME}-{q}.gguf", "size_gb": round(os.path.getsize(f"{OUTDIR}/{NAME}-{q}.gguf") / 1e9, 2),
             "sha256": sha256(f"{OUTDIR}/{NAME}-{q}.gguf")} for q in QUANTS}
print(json.dumps(FILES, indent=1))
os.remove(bf16); shutil.rmtree(f"{WORK}/merged")   # free scratch space""")

md("## 5. Quantized files on the CPU\nEach file is served by `llama-server` with GPU off, and every case is sent as a raw completion with the exact training prompt, greedy decoding.")
code("""import urllib.request, signal
def post(url, payload, timeout=900):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())
def serve(path, port=8080):
    p = subprocess.Popen(["/tmp/llama.cpp/build/bin/llama-server", "-m", path, "-c", "4096", "--port", str(port),
                          "-t", str(os.cpu_count()), "-ngl", "0", "--no-webui"], stdout=subprocess.DEVNULL, stderr=open("/tmp/server.log", "w"))
    for _ in range(600):
        try:
            if json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).read()).get("status") == "ok":
                return p
        except Exception:
            pass
        time.sleep(1)
    p.kill(); raise RuntimeError(open("/tmp/server.log").read()[-2000:])
CPU_TIMINGS = {}
for q in EVAL_QUANTS:
    srv = serve(FILES[q]["path"])
    texts, tps = [], []
    t0 = time.time()
    for i, r in enumerate(rows):
        out = post("http://127.0.0.1:8080/completion", {"prompt": chat_prompt(prompt_of(r["story"])), "n_predict": 512,
                   "temperature": 0, "top_k": 1, "cache_prompt": True, "stop": ["<|im_end|>"]})
        texts.append(out["content"]); tps.append(out.get("timings", {}))
        if i % 10 == 0:
            print(f"  {q}: {i + 1}/{len(rows)} done, {time.time() - t0:.0f} s")
    evaluate(f"{q} GGUF (CPU, {os.cpu_count()} threads)", texts, time.time() - t0)
    CPU_TIMINGS[q] = {"prompt_tok_per_s": round(sum(t.get("prompt_per_second", 0) for t in tps) / len(tps), 1),
                      "gen_tok_per_s": round(sum(t.get("predicted_per_second", 0) for t in tps) / len(tps), 1)}
    srv.send_signal(signal.SIGINT); srv.wait(timeout=60)
print(json.dumps(CPU_TIMINGS, indent=1))""")

md("## 6. CPU speed with llama-bench")
code("""BENCH = {}
for q in QUANTS:
    out = subprocess.run(["/tmp/llama.cpp/build/bin/llama-bench", "-m", FILES[q]["path"], "-p", "512", "-n", "128",
                          "-t", str(os.cpu_count()), "-ngl", "0", "-o", "json"], capture_output=True, text=True)
    try:
        BENCH[q] = {("prompt 512" if b["n_prompt"] else "generate 128"): round(b["avg_ts"], 1) for b in json.loads(out.stdout)}
    except Exception:
        BENCH[q] = {"error": out.stderr[-500:]}
print(json.dumps(BENCH, indent=1))""")

md("## 7. What quantization costs")
code("""names = list(RESULTS)
ref_name = next((n for n in names if n.startswith("full precision")), None)
table = []
for n in names:
    s = RESULTS[n]["summary"]
    row = {"model": n, "exact_last_day_%": s["last_day"], "json_%": s["json"], "article_%": s["article"],
           "dangerous_errors": s["dangerous_errors"], "seconds_per_case": s["seconds_per_case"]}
    if ref_name and n != ref_name:
        a, b = RESULTS[ref_name]["per_case"], RESULTS[n]["per_case"]
        row["same_outcome_as_full_precision_%"] = round(100 * sum(x == y for x, y in zip(a, b)) / len(a), 1)
        row["fixed_vs_broken"] = f"{sum((not x) and y for x, y in zip(a, b))} fixed / {sum(x and not y for x, y in zip(a, b))} broken"
    q = next((q for q in QUANTS if n.startswith(q)), None)
    if q:
        row["file_gb"] = FILES[q]["size_gb"]
    table.append(row)
for r in table:
    print(r)
summary = {"adapter": ADAPTER, "base": BASE, "n_cases": len(rows), "case_ids": [r["id"] for r in rows], "files": FILES,
           "cpu_threads": os.cpu_count(), "cpu_timings": CPU_TIMINGS, "llama_bench_tok_per_s": BENCH, "table": table,
           "outputs": {n: RESULTS[n]["texts"] for n in names}}
json.dump(summary, open(f"{OUTDIR}/offline_results.json", "w"), indent=1, ensure_ascii=False)
print("saved", f"{OUTDIR}/offline_results.json")""")

md("## 8. One account, start to finish, offline\nThe same command a lawyer would run on a laptop: local model, local Reckoner, nothing sent anywhere.")
code("""srv = serve(FILES[EVAL_QUANTS[0]]["path"])
open("account.txt", "w", encoding="utf-8").write(rows[0]["story"])
!python parisima_offline.py --file account.txt
!python parisima_offline.py --file account.txt --note
srv.send_signal(signal.SIGINT); srv.wait(timeout=60)""")

md("## 9. Bundle (and optional upload)")
code("""bundle = f"{OUTDIR}/bundle"
os.makedirs(bundle, exist_ok=True)
for q in QUANTS:
    shutil.move(FILES[q]["path"], f"{bundle}/{NAME}-{q}.gguf")
for f in ("Modelfile", "parisima_offline.py", "reckoner.py", "prompts.py", "guard.py", "note.py"):
    shutil.copy(f, bundle)
shutil.copy(f"{OUTDIR}/offline_results.json", bundle)
rows_md = "\\n".join(f"| {r['model']} | {r['exact_last_day_%']}% | {r['dangerous_errors']} | {r.get('same_outcome_as_full_precision_%', '-')} | {r['seconds_per_case']} |" for r in table)
files_md = "\\n".join(f"| `{NAME}-{q}.gguf` | {FILES[q]['size_gb']} GB | `{FILES[q]['sha256'][:16]}...` |" for q in QUANTS)
card = f\"\"\"---
license: apache-2.0
base_model: {BASE}
tags: [gguf, llama.cpp, ollama, legal, india, limitation-act, offline]
language: [en, hi, mr, ta, te, kn, bn]
---
# PARISIMA reader 4B, GGUF (offline)

Quantized build of [{ADAPTER}](https://huggingface.co/{ADAPTER}), the reader that turns a client's account of an Indian civil dispute
(7 languages) into a case-file JSON. The deadline itself is computed by the deterministic Reckoner (`reckoner.py`), not by the model.
Everything runs on your own computer, so a client's privileged account never leaves it.

| File | Size | SHA-256 |
|---|---|---|
{files_md}

## Accuracy and speed on {len(rows)} fixed test cases ({N_PER_LANG} per language)

| Model | Exact last day | Dangerous errors | Same outcome as full precision (%) | Seconds per case |
|---|---|---|---|---|
{rows_md}

CPU numbers are from a Kaggle CPU with {os.cpu_count()} threads; a recent laptop is usually faster. llama-bench tokens per second: `{json.dumps(BENCH)}`.

## Run it
```bash
llama-server -m {NAME}-Q4_K_M.gguf -c 4096 --port 8080
python parisima_offline.py --file account.txt
# or: ollama create parisima -f Modelfile && python parisima_offline.py --backend ollama --file account.txt
```
The output is a computation for a lawyer to check, not legal advice.
\"\"\"
open(f"{bundle}/README.md", "w").write(card)
print(card[:3000])
token = None
if UPLOAD_TO_HF:
    try:
        from kaggle_secrets import UserSecretsClient
        token = UserSecretsClient().get_secret("HF_TOKEN")
    except Exception:
        print("No HF_TOKEN secret attached, so nothing was uploaded. The bundle is in this notebook's Output.")
if token:
    from huggingface_hub import HfApi
    api = HfApi(token=token)
    api.create_repo(HF_REPO, exist_ok=True)
    api.upload_folder(folder_path=bundle, repo_id=HF_REPO, commit_message="PARISIMA reader GGUF build with offline results")
    print("uploaded to https://huggingface.co/" + HF_REPO)""")

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
      "language_info": {"name": "python"}, "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}}, "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print("wrote", OUT, len(cells), "cells", round(OUT.stat().st_size / 1e6, 2), "MB")
