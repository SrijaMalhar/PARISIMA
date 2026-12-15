"""Builds eval/parisima_real_judgments_kaggle_models.ipynb: the real-judgment test run from the weights on Kaggle Models.

The notebook attaches the three PARISIMA adapters published on Kaggle Models as inputs (no Hugging Face download for
them), runs each, and the untrained base, on the 23 accounts written from real judgments, with the exact scripts
in this repo (eval/real_judgments_run.py and eval/real_judgments_score.py). It shows the Kaggle weights are the
released weights: on a CPU, the Hugging Face copy of the 1,927-row reader gave the same answers.

  python eval/build_kaggle_models_notebook.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/parisima_real_judgments_kaggle_models.ipynb"
FILES = ["prompts.py", "reckoner.py", "guard.py", "eval/score.py", "eval/real_judgments_run.py",
         "eval/real_judgments_score.py", "data/real_accounts.jsonl"]
# Kaggle Models handle -> the name the scorer reports it under
MODELS = {
    "srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a/PyTorch/default/1": "parisima-1927",
    "srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e/PyTorch/default/1": "parisima-1390",
    "srijamalhar/adaption_indi-cf04d4a9-0707-4777-aad7-78e9505d5047/PyTorch/default/1": "ablation-adaptive-data",
}

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA on real judgments, from the weights on Kaggle Models

This notebook takes the PARISIMA readers **from Kaggle Models** (attached as inputs) and runs them, and the untrained
Qwen3.5-4B, on 23 client accounts written only from the facts of real Supreme Court of India, Delhi High Court and
Delhi trial-court judgments. None of these accounts was used in training.

Scored with the same scripts as the GitHub repo: the verdict the Reckoner reaches from the model's case file is compared
with the court's, and the exact last day with the one the Reckoner computes from the court's own facts.

| Kaggle model | What it is |
|---|---|
| [PARISIMA Limitation Reader, Qwen3.5-4B (1,927)](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a) | The recommended reader: 99.7% exact last day on PARISIMA-Bench |
| [PARISIMA Limitation Reader, Qwen3.5-4B (1,390)](https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e) | The first reader: 94.3% |
| [Ablation: trained on Adaptive Data rewrites](https://www.kaggle.com/models/srijamalhar/adaption_indi-cf04d4a9-0707-4777-aad7-78e9505d5047) | The same cases with Adaption's rewritten answers: 50.2% |

Settings: GPU T4, Internet on (only for the base model's weights). Code: https://github.com/SrijaMalhar/PARISIMA""")
code("!pip -q install -U transformers peft accelerate")
code("import os\nfor d in ('eval', 'data', 'results/real_judgments'):\n    os.makedirs(d, exist_ok=True)")
for f in FILES:
    code(f"%%writefile {f}\n" + (ROOT / f).read_text(encoding="utf-8"))
code("""import glob, os
# Each attached Kaggle model is mounted under /kaggle/input; find the folder that holds its adapter.
FOUND = {}
for cfg in glob.glob('/kaggle/input/**/adapter_config.json', recursive=True):
    FOUND[os.path.dirname(cfg)] = open(cfg).read()
for d in FOUND: print(d)
HANDLES = """ + json.dumps(MODELS, indent=1) + """
ADAPTERS = {}
for handle, name in HANDLES.items():
    slug = handle.split('/')[1].lower()
    hit = [d for d in FOUND if slug in d.lower()]
    assert hit, 'attach the Kaggle model ' + handle
    ADAPTERS[name] = hit[0]
print(ADAPTERS)""")
code("""import subprocess, sys
for name, path in ADAPTERS.items():
    subprocess.run([sys.executable, 'eval/real_judgments_run.py', '--name', name, '--adapter', path], check=True)
subprocess.run([sys.executable, 'eval/real_judgments_run.py', '--name', 'base-4b'], check=True)""")
code("""import subprocess, sys
print(subprocess.run([sys.executable, 'eval/real_judgments_score.py'], capture_output=True, text=True).stdout)
print(open('results/real_judgments.md').read())""")

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT)
