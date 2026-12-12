import os, json, subprocess, sys, time, urllib.request
B = os.environ.get("LLAMA_CPP", "llama.cpp") + "/build/bin/llama-server"
ids, hf = [list(map(int, l.split())) for l in open("hf_greedy.txt").read().splitlines()]
def run(path, port):
    p = subprocess.Popen([B, "-m", path, "-c", "512", "--port", str(port), "-t", "2", "-ngl", "0", "--no-webui"], stdout=subprocess.DEVNULL, stderr=open(f"srv_{port}.log", "w"))
    for _ in range(120):
        try:
            if json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=2).read()).get("status") == "ok": break
        except Exception: time.sleep(0.5)
    req = urllib.request.Request(f"http://127.0.0.1:{port}/completion", data=json.dumps({"prompt": ids, "n_predict": len(hf), "temperature": 0, "top_k": 1, "return_tokens": True, "ignore_eos": True}).encode(), headers={"Content-Type": "application/json"})
    out = json.loads(urllib.request.urlopen(req, timeout=120).read())
    p.terminate(); p.wait()
    return out["tokens"]
for i, f in enumerate(sys.argv[1:]):
    toks = run(f, 8090 + i)
    same = sum(a == b for a, b in zip(toks, hf))
    print(f"{f:18s} greedy tokens {toks} | match HF transformers on {same}/{len(hf)}")
print("HF transformers    greedy tokens", hf)
