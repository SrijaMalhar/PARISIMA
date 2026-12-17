"""Runs the offline GGUF notebook end to end on CPU with the tiny random Qwen3.5 model instead of the 4B model."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.getcwd())
from IPython.core.inputtransformer2 import TransformerManager
TINY = os.environ.get("TINY_DIR", os.path.dirname(os.path.abspath(__file__)))
nb = json.load(open(sys.argv[1]))
tm = TransformerManager()
ns = {"__name__": "__main__"}
class FakeIPython:
    def system(self, cmd):
        cmd = cmd.format(**{k: v for k, v in ns.items() if isinstance(v, (str, int, float))})
        if "convert_hf_to_gguf.py" in cmd:   # dummy-vocab wrapper; the real tokenizer is not available here
            cmd = cmd.replace("/tmp/llama.cpp/convert_hf_to_gguf.py", f"{TINY}/convert_tiny.py")
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=dict(os.environ, LLAMA_CPP="/tmp/llama.cpp"))
        out = (r.stdout + r.stderr).strip().splitlines()
        print(f"$ {cmd[:110]}  -> exit {r.returncode}")
        for l in [l for l in out if "Warning" not in l and "it/s" not in l][-6:]:
            print("   ", l[:160])
        if r.returncode != 0:
            raise RuntimeError("command failed: " + cmd)
ns["get_ipython"] = lambda: FakeIPython()
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
    first = src.split("\n")[0]
    if first.startswith("%%bash"): print(f"--- cell {i}: install/build skipped (llama.cpp prebuilt here)"); continue
    if first.startswith("%%writefile"):
        open(first.split()[1], "w").write(src.split("\n", 1)[1]); continue
    if 'ADAPTER = "Srija9632' in src:
        src = src.replace('"Srija9632/adaption_indian_civil_case_extraction"', f'"{TINY}/tiny_adapter"').replace('"Qwen/Qwen3.5-4B"', f'"{TINY}/tiny_base"').replace("N_PER_LANG = 7", "N_PER_LANG = 1")
    src = src.replace('assert free_gb(WORK) > 22', 'assert free_gb(WORK) > 1')
    src = src.replace("--dtype bfloat16", "--dtype float32")
    exec(compile(tm.transform_cell(src), f"cell{i}", "exec"), ns)
    print(f"--- cell {i} ok")
print("OFFLINE NOTEBOOK SMOKE RUN COMPLETE")
print(json.dumps(ns.get("table"), indent=1)[:1500])
