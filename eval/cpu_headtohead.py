"""PARISIMA head-to-head on a CPU: the base Qwen3.5-4B against the trained reader, same 299 cases, no GPU.

Both models run as Q4_K_M GGUF files in llama.cpp, with the exact training prompt, greedy decoding and the same
512-token limit, so the only difference between the two runs is the LoRA training. Every answer is scored by the
same Reckoner, scorer and grounding guard used for the 9 hosted models.

  base    ggml-org/Qwen3.5-4B-GGUF          Qwen3.5-4B-Q4_K_M.gguf      (the official llama.cpp build of the base)
  trained Srija9632/parisima-reader-4b-GGUF  parisima-reader-4b-Q4_K_M.gguf

Usage (a Kaggle CPU notebook with Internet on; about 45 s a case on 4 threads):
  python eval/cpu_headtohead.py --model trained                    # all 299 cases
  python eval/cpu_headtohead.py --model base --start 0 --end 150   # a shard, so two notebooks can share the work
  python eval/cpu_headtohead.py --model trained --cases data/real_accounts.jsonl   # accounts written from real judgments
Results are saved after every case to <out>/cpu_<model>_<start>_<end>.json, and a rerun resumes where it stopped.
`python eval/cpu_merge.py <files...>` combines shards and computes the paired statistics.
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "eval")]

MODELS = {
    "base": ("ggml-org/Qwen3.5-4B-GGUF", "Qwen3.5-4B-Q4_K_M.gguf"),
    "trained": ("Srija9632/parisima-reader-4b-GGUF", "parisima-reader-4b-Q4_K_M.gguf"),
}


def sh(cmd, **kw):
    print("$", cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True, **kw)


def build_llama(dest="/tmp/llama.cpp"):
    server = f"{dest}/build/bin/llama-server"
    if os.path.exists(server):
        return server
    sh(f"rm -rf {dest} && git clone -q --depth 1 https://github.com/ggml-org/llama.cpp.git {dest}")
    sh(f"cmake -S {dest} -B {dest}/build -DGGML_CUDA=OFF -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > /tmp/cmake.log")
    sh(f"cmake --build {dest}/build --target llama-server -j {os.cpu_count()} > /tmp/build.log")
    return server


def fetch(repo, name):
    try:
        from huggingface_hub import hf_hub_download
    except ImportError:
        sh(f"{sys.executable} -m pip -q install huggingface_hub")
        from huggingface_hub import hf_hub_download
    return hf_hub_download(repo, name)


def serve(server, path, port):
    log = open("/tmp/server.log", "w")
    p = subprocess.Popen([server, "-m", path, "-c", "4096", "--port", str(port), "-t", str(os.cpu_count()),
                          "-ngl", "0", "--no-webui"], stdout=subprocess.DEVNULL, stderr=log)
    for _ in range(900):
        try:
            if json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).read()).get("status") == "ok":
                return p
        except Exception:
            pass
        time.sleep(1)
    p.kill()
    raise RuntimeError(open("/tmp/server.log").read()[-3000:])


def post(url, payload, timeout=1800):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def chat_prompt(text):
    # Exactly what apply_chat_template(..., enable_thinking=False) renders for Qwen3.5, and what the reader was trained on.
    return "<|im_start|>user\n" + text.strip() + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=sorted(MODELS), required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=299)
    ap.add_argument("--out", default="/kaggle/working" if os.path.isdir("/kaggle/working") else "out")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--cases", default="data/test_299.jsonl", help="JSONL with id, lang, story, case, label (default: the 299 test cases)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    rows = sorted((json.loads(l) for l in open(os.path.join(ROOT, a.cases), encoding="utf-8")), key=lambda r: r["id"])
    rows = rows[a.start:a.end]
    from prompts import READER_INSTRUCTIONS as instructions   # the exact reader prompt used in training
    assert instructions.startswith("Read the client's account"), "wrong prompt"
    tag = "" if a.cases == "data/test_299.jsonl" else os.path.splitext(os.path.basename(a.cases))[0] + "_"
    path_out = os.path.join(a.out, f"cpu_{tag}{a.model}_{a.start}_{a.end}.json")
    done = json.load(open(path_out)) if os.path.exists(path_out) else {"answers": {}}

    repo, name = MODELS[a.model]
    server = build_llama()
    commit = subprocess.run("git -C /tmp/llama.cpp log -1 --format=%h", shell=True, capture_output=True, text=True).stdout.strip()
    gguf = fetch(repo, name)
    done.update(model=a.model, repo=repo, file=name, size_gb=round(os.path.getsize(gguf) / 1e9, 2), llama_cpp=commit,
                threads=os.cpu_count(), start=a.start, end=a.end, n_predict=512, decoding="greedy")
    srv = serve(server, gguf, a.port)
    t0 = time.time()
    try:
        for i, r in enumerate(rows):
            if r["id"] in done["answers"]:
                continue
            t = time.time()
            out = post(f"http://127.0.0.1:{a.port}/completion",
                       {"prompt": chat_prompt(instructions + "\n\nClient's account:\n" + r["story"]), "n_predict": 512,
                        "temperature": 0, "top_k": 1, "cache_prompt": True, "stop": ["<|im_end|>"]})
            done["answers"][r["id"]] = {"text": out["content"], "seconds": round(time.time() - t, 1),
                                        "tokens": out.get("tokens_predicted")}
            json.dump(done, open(path_out + ".tmp", "w"), ensure_ascii=False)
            os.replace(path_out + ".tmp", path_out)
            n = len(done["answers"])
            if n % 10 == 0 or n == len(rows):
                print(f"{a.model}: {n}/{len(rows)} done, {time.time() - t0:.0f} s this session", flush=True)
    finally:
        srv.send_signal(signal.SIGINT)
        try:
            srv.wait(timeout=60)
        except Exception:
            srv.kill()

    from score import score_reader, summarise
    res = [score_reader(done["answers"][r["id"]]["text"], r["case"], r["label"]) for r in rows]
    done["summary"] = summarise(res)
    json.dump(done, open(path_out, "w"), ensure_ascii=False)
    print(json.dumps({"model": a.model, "cases": len(rows), **done["summary"]}), flush=True)
    shutil.copy(path_out, os.path.join(a.out, "latest.json"))


if __name__ == "__main__":
    main()
