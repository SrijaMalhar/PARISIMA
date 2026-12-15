"""Builds offline/parisima_offline_cpu_kaggle.ipynb: the 4-bit PARISIMA reader from Kaggle Models, on a CPU, no GPU.

The notebook attaches the GGUF variation of the recommended reader on Kaggle Models as its input, starts llama.cpp's
server on the CPU, and runs the offline CLI's exact prompt on the 23 accounts written from real judgments, then scores
them with the repo's scorer and prints one limitation note in full.

  python offline/build_cpu_notebook.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "offline/parisima_offline_cpu_kaggle.ipynb"
MODEL = "srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a/Gguf/q4_k_m/1"
FILES = ["prompts.py", "reckoner.py", "guard.py", "note.py", "offline/parisima_offline.py", "eval/score.py", "eval/analyze.py",
         "eval/gguf_eval.py", "eval/real_judgments_score.py", "data/real_accounts.jsonl"]

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA offline: the 4-bit reader on a CPU, from Kaggle Models

No GPU. The input is the [GGUF variation of the PARISIMA reader on Kaggle Models](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a)
(the 1,927-row reader merged into Qwen3.5-4B and quantized to Q4_K_M, 2.74 GB). llama.cpp serves it on this notebook's CPU,
and `parisima_offline.py`, the command a lawyer would run on a laptop, sends it the exact training prompt.

It runs the 23 client accounts written from real Supreme Court and Delhi court judgments (never used in training),
scores them with the same scorer as the GitHub repo, and prints one limitation note in full.

Settings: CPU, Internet on (only to download a prebuilt llama.cpp). Code: https://github.com/SrijaMalhar/PARISIMA""")
code("import os\nfor d in ('eval', 'data', 'offline', 'results/real_judgments'):\n    os.makedirs(d, exist_ok=True)")
for f in FILES:
    code(f"%%writefile {f}\n" + (ROOT / f).read_text(encoding="utf-8"))
code("""import glob, json, os, subprocess, time, urllib.request, zipfile
GGUF = glob.glob('/kaggle/input/**/*.gguf', recursive=True)
assert GGUF, 'attach the Kaggle model ' + """ + json.dumps(MODEL) + """
GGUF = GGUF[0]; print(GGUF, round(os.path.getsize(GGUF) / 1e9, 2), 'GB')
# A prebuilt CPU build of llama.cpp from its GitHub releases.
# The newest release that has a plain x64 Linux build (some releases, such as nightly tags, carry no binaries).
def linux_cpu(rel):
    return [a for a in rel['assets'] if 'ubuntu' in a['name'] and 'x64' in a['name']
            and not any(k in a['name'] for k in ('vulkan', 'cuda', 'rocm', 'sycl', 'openvino', 's390x', 'arm'))
            and a['name'].endswith(('.zip', '.tar.gz'))]
rels = json.load(urllib.request.urlopen('https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=30'))
rel = next(r for r in rels if linux_cpu(r))
asset = linux_cpu(rel)[0]
print('llama.cpp', rel['tag_name'], asset['name'])
urllib.request.urlretrieve(asset['browser_download_url'], asset['name'])
if asset['name'].endswith('.zip'):
    zipfile.ZipFile(asset['name']).extractall('llama')
else:
    import tarfile; tarfile.open(asset['name']).extractall('llama')
server = next(p for p in glob.glob('llama/**/llama-server', recursive=True))
os.chmod(server, 0o755)
env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(server))
proc = subprocess.Popen([server, '-m', GGUF, '-c', '4096', '-t', str(os.cpu_count()), '--port', '8080'],
                        stdout=open('server.log', 'w'), stderr=subprocess.STDOUT, env=env)
for _ in range(120):
    try:
        if json.load(urllib.request.urlopen('http://127.0.0.1:8080/health')).get('status') == 'ok': break
    except Exception: pass
    time.sleep(5)
print(open('server.log').read()[-600:])""")
code("""import subprocess, sys
r = subprocess.run([sys.executable, 'eval/gguf_eval.py', '--name', 'parisima-1927-q4', '--set', 'real'], capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-2000:])
print(subprocess.run([sys.executable, 'eval/real_judgments_score.py'], capture_output=True, text=True).stdout)
print(open('results/real_judgments.md').read())""")
code("""import subprocess, sys, json
acc = [json.loads(l) for l in open('data/real_accounts.jsonl')]
one = next(a for a in acc if a['id'] == 'R18')
open('account.txt', 'w').write(one['story'])
print(one['name'], '| court:', one['court_verdict'])
print(subprocess.run([sys.executable, 'offline/parisima_offline.py', '--file', 'account.txt', '--note'], capture_output=True, text=True).stdout)""")

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "kaggle": {"accelerator": "none", "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT)
