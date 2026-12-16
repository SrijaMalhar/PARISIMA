"""Builds eval/parisima_candidates_kaggle.ipynb: a Kaggle T4 run of new candidate readers on every test set.

A candidate replaces the released reader only if it does better on the same tests. The notebook attaches a Kaggle
dataset holding the candidate adapters (one folder each, as AutoScientist exports them) and runs each one, with the
same prompt, chat template and greedy decoding as every other number in the repo (eval/real_judgments_run.py), on:
  - PARISIMA-Bench, all 299 held-out accounts (data/test_299.jsonl)
  - PARISIMA-Bench Hard, 300 accounts (pinned sha256)
  - the 23 accounts written from real judgments (data/real_accounts.jsonl)
It saves the raw answers; eval/score_candidates.py scores them with the repo's judge, guard and Wilson intervals.

  python eval/build_candidates_notebook.py <kaggle-dataset-handle> <name>=<part of its folder path> ...
The released 1,927-row reader is attached from Kaggle Models and run on the same sets as the control
(parisima-1927=6edc8fe5), so every comparison is made on the same hardware and software.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/parisima_candidates_kaggle.ipynb"
FILES = ["prompts.py", "eval/real_judgments_run.py", "data/real_accounts.jsonl", "data/test_299.jsonl"]
HARD_URL = "https://huggingface.co/datasets/Srija9632/parisima-bench/resolve/main/hard/hard_test_300.jsonl"
HARD_SHA256 = "5b15428876fc799d6745fb151eb3029eddd9db89766b2fd05c0875756dc2c32e"


def main():
    handle = sys.argv[1]
    args = sys.argv[2:]
    # --sets bench299,hard300,real picks the test sets (default all three); --no-control leaves out the released reader.
    control = "--no-control" not in args
    args = [x for x in args if x != "--no-control"]
    chosen = ["real", "bench299", "hard300"]
    if "--sets" in args:
        i = args.index("--sets"); chosen = args[i + 1].split(","); args = args[:i] + args[i + 2:]
    files = {"real": "data/real_accounts.jsonl", "bench299": "data/test_299.jsonl", "hard300": "data/hard_test_300.jsonl"}
    sets = [[t, files[t]] for t in chosen]
    cands = dict(x.split("=", 1) for x in args)
    cells = []
    md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
    code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})
    md("# PARISIMA candidate readers on every test set\n\n"
       "New readers trained with Adaption AutoScientist, run on PARISIMA-Bench (299), PARISIMA-Bench Hard (300) and the 23 "
       "real-judgment accounts with the same prompt and greedy decoding as the released reader. A candidate is released only "
       "if it beats the released reader on these tests. Code: https://github.com/SrijaMalhar/PARISIMA")
    code("!pip -q install -U transformers peft accelerate")
    code("import os\nfor d in ('eval', 'data', 'results/real_judgments'):\n    os.makedirs(d, exist_ok=True)")
    for f in FILES:
        code(f"%%writefile {f}\n" + (ROOT / f).read_text(encoding="utf-8"))
    code(f"""import hashlib, urllib.request
raw = urllib.request.urlopen({HARD_URL!r}).read()
assert hashlib.sha256(raw).hexdigest() == {HARD_SHA256!r}
open('data/hard_test_300.jsonl', 'wb').write(raw)""")
    code("""import glob, os, subprocess, sys
CANDS = """ + json.dumps(cands) + """
SETS = """ + json.dumps(sets) + """
CONTROL = """ + json.dumps(control) + """
found = {os.path.dirname(c) for c in glob.glob('/kaggle/input/**/adapter_config.json', recursive=True)}
print(found)
# The released reader, attached from Kaggle Models, is the control: same hardware, same software, same prompt.
if CONTROL:
    CANDS = {'parisima-1927': '6edc8fe5', **CANDS}
for name, folder in CANDS.items():
    path = next(d for d in found if folder in d)
    for tag, accounts in SETS:
        subprocess.run([sys.executable, 'eval/real_judgments_run.py', '--name', f'{name}_{tag}', '--adapter', path,
                        '--accounts', accounts], check=True)""")
    nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                       "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}},
          "nbformat": 4, "nbformat_minor": 5}
    OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", OUT, "for", handle)


if __name__ == "__main__":
    main()
