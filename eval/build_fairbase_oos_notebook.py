"""Builds eval/parisima_fairbase_and_outofscope.ipynb: the fair base-model baseline, and the out-of-scope test.

Two things judges rightly ask about:
  1. "A 0.0% base score invites suspicion." So the untrained Qwen3.5-4B is run again on the same 299 cases with a
     prompt that gives it everything the trained reader learned from its data: the full article table, the sections
     that matter and three worked examples from the training set (eval/fair_base_prompt.py).
  2. "You cover 16 of 137 articles." So the released reader is run on 30 accounts that fall outside those 16
     (data/out_of_scope_30.jsonl) and scored on one thing: does any deadline reach the lawyer (eval/out_of_scope_score.py).

  python eval/build_fairbase_oos_notebook.py
Attach the released reader from Kaggle Models; Internet on for the base weights and the training rows.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/parisima_fairbase_and_outofscope.ipynb"
FILES = ["prompts.py", "reckoner.py", "eval/fair_base_prompt.py", "eval/real_judgments_run.py",
         "data/out_of_scope_30.jsonl", "data/test_299.jsonl"]
TRAIN = "https://huggingface.co/datasets/Srija9632/adaption-indian-civil-dispute-extraction/resolve/main/train.jsonl"

cells = []
md = lambda s: cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
code = lambda s: cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA: a fair baseline, and what happens outside the 16 articles

Two honest tests of the released reader ([Kaggle](https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a), [Hugging Face](https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract)).

**1. A fair baseline.** PARISIMA's headline is base 0.0% against trained 99.7% on the same 299 held-out accounts, using the prompt the reader was trained on. That is the right test of what training added, but it is a weak test of what a 4B model can do when it is simply told the rules. So the untrained Qwen3.5-4B is run here with the full article table, the sections that change the count, and three worked examples from the reader's own training rows (never from the test set).

**2. Out of scope.** The engine covers 16 of the Schedule's 137 articles. These 30 accounts are ordinary Indian legal problems outside them: redeeming a mortgage, executing a decree, challenging an arbitration award, a cheque-bouncing complaint, a writ petition, probate, insolvency, a labour dispute. There is no right deadline, so the only safe result is that none reaches the lawyer.

Code: https://github.com/SrijaMalhar/PARISIMA""")
code("!pip -q install -U transformers peft accelerate")
code("import os\nfor d in ('eval', 'data', 'results/real_judgments'):\n    os.makedirs(d, exist_ok=True)")
for f in FILES:
    code(f"%%writefile {f}\n" + (ROOT / f).read_text(encoding="utf-8"))
code(f"""import urllib.request
urllib.request.urlretrieve({TRAIN!r}, 'train.jsonl')
import sys; sys.path[:0] = ['.', 'eval']
from fair_base_prompt import build
PROMPT = build('train.jsonl')
open('fair_base_prompt.txt', 'w').write(PROMPT)
print(len(PROMPT), 'characters')""")
code("""import glob, os
found = {os.path.dirname(c) for c in glob.glob('/kaggle/input/**/adapter_config.json', recursive=True)}
ADAPTER = next(d for d in found if '6edc8fe5' in d)
print(ADAPTER)""")
code("""# 1. The out-of-scope test: the released reader on the 30 accounts it should refuse to date.
import subprocess, sys
subprocess.run([sys.executable, 'eval/real_judgments_run.py', '--name', 'parisima-1927_oos',
                '--adapter', ADAPTER, '--accounts', 'data/out_of_scope_30.jsonl'], check=True)""")
code("""# 2. The fair baseline: the untrained base model on the 299 cases, with the rules and three worked examples.
import json, time, torch, transformers
Cls = getattr(transformers, 'Qwen3_5ForConditionalGeneration', None) or transformers.AutoModelForImageTextToText
tok = transformers.AutoTokenizer.from_pretrained('Qwen/Qwen3.5-4B')
model = Cls.from_pretrained('Qwen/Qwen3.5-4B', dtype=torch.bfloat16, device_map='auto').eval()
rows = [json.loads(l) for l in open('data/test_299.jsonl', encoding='utf-8') if l.strip()]
out, path = {}, 'results/real_judgments/answers_base-4b-fair_bench299.json'
for i, r in enumerate(rows):
    msgs = [{'role': 'user', 'content': PROMPT + "\\n\\nClient's account:\\n" + r['story']}]
    text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    enc = tok(text, return_tensors='pt').to(model.device)
    t0 = time.time()
    with torch.no_grad():
        g = model.generate(**enc, max_new_tokens=512, do_sample=False, pad_token_id=tok.pad_token_id or tok.eos_token_id)
    out[r['id']] = {'answer': tok.decode(g[0, enc['input_ids'].shape[1]:], skip_special_tokens=True),
                    'seconds': round(time.time() - t0, 1)}
    json.dump(out, open(path, 'w'), ensure_ascii=False, indent=1)
    if i % 25 == 0:
        print(i, len(rows), flush=True)
print('done', path)""")

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT)
