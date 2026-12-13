"""Builds eval/parisima_v2_eval_kaggle.ipynb: score PARISIMA readers on three test sets with one scorer.

  1. PARISIMA-Bench (299 held-out accounts, 7 languages)            data/test_299.jsonl
  2. PARISIMA-Bench Hard (300 held-out accounts with distractor dates) data/hard_test_300.jsonl
  3. Client accounts written from 23 client accounts written from 26 real judgments                    data/real_accounts.jsonl

Every answer goes through the grounding guard and the Reckoner, and is scored on the exact last day (an "ask" case is
right only if the reader leaves the start date empty). Exact McNemar tests compare each model with the first one.
Usage: python3 eval/build_v2_notebook.py "name=hf_repo" ["name=hf_repo" ...]
       "repo@revision" loads a branch; a name starting with "base" loads that repo as an untrained base model;
       otherwise the base model is read from the adapter's own config.
"""
import base64
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/parisima_v2_eval_kaggle.ipynb"
MODELS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
# Model sets already scored elsewhere, e.g. "base-4B:bench299" (the base model scored 0.0% there in results/headtohead_results.json).
SKIP = {}
for a in sys.argv[1:]:
    if a.startswith("skip:"):
        n, st = a[5:].split(":"); SKIP.setdefault(n, []).append(st)
READER = (ROOT / "prompts.py").read_text().split('READER_INSTRUCTIONS = """')[1].split('"""')[0]
SETS = {"bench299": "data/test_299.jsonl", "hard300": "data/hard_test_300.jsonl", "real23": "data/real_accounts.jsonl"}
import os
# Sets that are not in this repo are downloaded in the notebook from Hugging Face and checked against a pinned sha256.
REMOTE = {}
if os.environ.get("HARD300_URL"):
    REMOTE["hard300"] = (os.environ["HARD300_URL"], os.environ["HARD300_SHA256"])
B64 = {k: base64.b64encode(gzip.compress((ROOT / v).read_bytes(), 9)).decode() for k, v in SETS.items() if k not in REMOTE}
SRC = {n: (ROOT / n).read_text() for n in ("reckoner.py", "guard.py")}

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md("""# PARISIMA v2: three test sets, one scorer

Scores each reader on PARISIMA-Bench (299), PARISIMA-Bench Hard (300 accounts with distractor dates, never trained on)
and the client accounts written from 23 client accounts written from 26 real judgments. Exact last day after the Reckoner; the grounding guard is
reported separately. Greedy decoding. GPU T4, Internet on.""")
code("!pip -q install -U transformers peft accelerate")
for n, s in SRC.items():
    code(f"%%writefile {n}\n" + s)
code("import base64, gzip, json, hashlib, urllib.request\nB64 = " + json.dumps(B64) + "\nREMOTE = " + json.dumps(REMOTE) + "\nDATA = {k: [json.loads(l) for l in gzip.decompress(base64.b64decode(v)).decode().splitlines() if l.strip()] for k, v in B64.items()}\nfor k, (url, sha) in REMOTE.items():\n    raw = urllib.request.urlopen(url).read()\n    assert hashlib.sha256(raw).hexdigest() == sha, k + ' does not match its pinned sha256'\n    DATA[k] = [json.loads(l) for l in raw.decode().splitlines() if l.strip()]\nprint({k: len(v) for k, v in DATA.items()})")
code("READER_INSTRUCTIONS = " + json.dumps(READER) + "\nSKIP = " + json.dumps(SKIP) + "\nMODELS = " + json.dumps(MODELS, indent=1) + "\n\ndef prompt_of(story):\n    return READER_INSTRUCTIONS + \"\\n\\nClient's account:\\n\" + story")
code(r'''import re, os, time, math, torch, transformers
from transformers import AutoTokenizer
from peft import PeftModel
from reckoner import reckon
from guard import check
ModelCls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16

def parse_json(text):
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    m = re.search(r"\{.*\}", t, flags=re.S)
    try:
        o = json.loads(m.group(0)) if m else None
        return o if isinstance(o, dict) else None
    except Exception:
        return None

def outcome(case):
    try:
        r = reckon(case).to_dict()
        return r["status"], r.get("verdict"), r.get("last_day")
    except Exception:
        return ("invalid", None, None)

def right(pred, gold_label):
    if pred is None:
        return False
    st, v, ld = outcome(pred)
    if gold_label["status"] == "ask":
        return st == "ask"
    return st == "decided" and ld == gold_label["last_day"]

def run_model(name, repo):
    repo, _, rev = repo.partition("@")
    rev = rev or None
    if name.startswith("base"):
        base_id = repo
    else:
        from peft import PeftConfig
        base_id = PeftConfig.from_pretrained(repo, revision=rev).base_model_name_or_path
    tok = AutoTokenizer.from_pretrained(base_id); tok.padding_side = "left"
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    m = ModelCls.from_pretrained(base_id, dtype=dtype, device_map="auto")
    if not name.startswith("base"):
        m = PeftModel.from_pretrained(m, repo, revision=rev)
    m.eval()
    def chat(p):
        msgs = [{"role": "user", "content": p}]
        try: return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        except TypeError: return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    out = {}
    for set_name, rows in DATA.items():
        order = sorted(range(len(rows)), key=lambda i: len(rows[i]["story"]))
        texts = {}
        t0 = time.time()
        if set_name in SKIP.get(name, []):
            print(f"{name}: {set_name} skipped (measured in an earlier run)"); continue
        cache = f"answers_{name}_{set_name}.json"
        if os.path.exists(cache):
            out[set_name] = json.load(open(cache)); print(f"{name}: {set_name} loaded from {cache}"); continue
        def gen(idx):
            # Generate for a batch; on a GPU out-of-memory error, split the batch in half and try again.
            try:
                enc = tok([chat(prompt_of(rows[i]["story"])) for i in idx], return_tensors="pt", padding=True).to(m.device)
                with torch.no_grad():
                    g = m.generate(**enc, max_new_tokens=512, do_sample=False, pad_token_id=tok.pad_token_id)
                for i, t in zip(idx, tok.batch_decode(g[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)):
                    texts[i] = t
                del enc, g
            except torch.OutOfMemoryError:
                torch.cuda.empty_cache()
                if len(idx) == 1:
                    texts[idx[0]] = ""; print("   out of memory on one account; answer left empty:", rows[idx[0]]["id"]); return
                h = len(idx) // 2; gen(idx[:h]); gen(idx[h:])
        for k in range(0, len(order), 8):
            gen(order[k:k + 8])
            torch.cuda.empty_cache()
        out[set_name] = [texts[i] for i in range(len(rows))]
        json.dump(out[set_name], open(cache, "w"), ensure_ascii=False)
        print(f"{name}: {set_name} done in {time.time() - t0:.0f}s")
    del m; torch.cuda.empty_cache()
    return out

ANSWERS = {}
for name, repo in MODELS.items():
    ANSWERS[name] = run_model(name, repo)
json.dump(ANSWERS, open("v2_answers.json", "w"), ensure_ascii=False)''')
code(r'''from math import comb
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)
def mcnemar(a, b):
    x = sum(1 for p, q in zip(a, b) if p and not q); y = sum(1 for p, q in zip(a, b) if q and not p); n = x + y
    if n == 0: return x, y, 1.0
    k = min(x, y); return x, y, min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
RESULTS = {}
first = list(MODELS)[0]
for set_name, rows in DATA.items():
    RESULTS[set_name] = {}
    flags = {}
    names = [n for n in MODELS if set_name in ANSWERS[n]]
    first = names[0]
    for name in names:
        preds = [parse_json(t) for t in ANSWERS[name][set_name]]
        gold = [r.get("label") or {"status": "decided", "last_day": None} for r in rows]
        if set_name == "real23":
            ok = [p is not None and outcome(p)[1] == r["court_verdict"] for p, r in zip(preds, rows)]
        else:
            ok = [right(p, g) for p, g in zip(preds, gold)]
        guard_ok = [p is not None and check(p, r["story"])["ok"] for p, r in zip(preds, rows)]
        given = [g and outcome(p)[0] == "decided" for g, p in zip(guard_ok, preds)]
        wrong_given = sum(1 for o, gv in zip(ok, given) if gv and not o)
        flags[name] = ok
        k = sum(ok); n = len(ok)
        RESULTS[set_name][name] = {"right": k, "n": n, "pct": round(100 * k / n, 1), "ci95": wilson(k, n),
                                   "valid_json": sum(p is not None for p in preds), "guard_passed": sum(guard_ok),
                                   "deadlines_given_after_guard": sum(given), "wrong_deadlines_after_guard": wrong_given}
        if name != first:
            x, y, p = mcnemar(ok, flags[first])
            RESULTS[set_name][name]["mcnemar_vs_" + first] = {"only_this_right": x, "only_other_right": y, "p": p}
        print(f"{set_name:9s} {name:34s} {k:3d}/{n} = {100*k/n:5.1f}%  guard passed {sum(guard_ok)}  wrong after guard {wrong_given}")
    if set_name == "real23":
        for i, r in enumerate(rows):
            print("   ", r["id"], r["court_verdict"], {nm: outcome(parse_json(ANSWERS[nm][set_name][i]))[1] for nm in names})
json.dump(RESULTS, open("v2_results.json", "w"), indent=1)
print(json.dumps(RESULTS, indent=1))''')

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT, "models:", MODELS)
