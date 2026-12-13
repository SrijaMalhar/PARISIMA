"""Builds eval/parisima_real_judgments_kaggle.ipynb: run the PARISIMA readers on the client accounts written from real
judgments and save every raw answer, the guard's reasons and the Reckoner's result, so each miss can be traced.

Run:  python3 eval/build_real_notebook.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "eval/parisima_real_judgments_kaggle.ipynb"
READER = (ROOT / "prompts.py").read_text().split('READER_INSTRUCTIONS = """')[1].split('"""')[0]
REAL = [json.loads(l) for l in open(ROOT / "data/real_accounts.jsonl", encoding="utf-8")]
SRC = {n: (ROOT / n).read_text() for n in ("reckoner.py", "guard.py")}

cells = []
def md(s): cells.append({"cell_type": "markdown", "metadata": {}, "source": s})
def code(s): cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s})

md(f"""# PARISIMA on real judgments: every answer, every reason

{len(REAL)} client accounts written only from the facts of reported Supreme Court and Delhi High Court judgments. Each
reader writes a case file; the grounding guard checks it against the account; the Reckoner computes the verdict; the
result is compared with what the court decided. Every raw answer is saved to `real_judgments_outputs.json`.

Settings: GPU T4, Internet on. About 10 minutes.""")
code("!pip -q install -U transformers peft accelerate")
for n, s in SRC.items():
    code(f"%%writefile {n}\n" + s)
code("READER_INSTRUCTIONS = " + json.dumps(READER) + "\n\ndef prompt_of(story):\n    return READER_INSTRUCTIONS + \"\\n\\nClient's account:\\n\" + story")
code("REAL = json.loads(" + json.dumps(json.dumps(REAL, ensure_ascii=False)) + ")" if False else
     "import json\nREAL = json.loads(" + json.dumps(json.dumps(REAL, ensure_ascii=False), ensure_ascii=False) + ")\nprint(len(REAL), 'accounts')")
code("""import re, time, torch, transformers
from transformers import AutoTokenizer
from peft import PeftModel
from reckoner import reckon
from guard import check

BASE = "Qwen/Qwen3.5-4B"
ADAPTERS = {"PARISIMA 4B, verified 1,927": "Srija9632/adaption_indian_civil_dispute_extract",
            "PARISIMA 4B, verified 1,390": "Srija9632/adaption_indian_civil_case_extraction"}
ModelCls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
tok = AutoTokenizer.from_pretrained(BASE)
dtype = torch.bfloat16 if torch.cuda.is_available() and torch.cuda.is_bf16_supported() else torch.float16
base = ModelCls.from_pretrained(BASE, dtype=dtype, device_map="auto"); base.eval()

def chat(p):
    msgs = [{"role": "user", "content": p}]
    try:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)

def parse_json(text):
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\\s*|\\s*```$", "", t)
    m = re.search(r"\\{.*\\}", t, flags=re.S)
    try:
        o = json.loads(m.group(0)) if m else None
        return o if isinstance(o, dict) else None
    except Exception:
        return None""")
code("""out = {}
for name, repo in ADAPTERS.items():
    m = PeftModel.from_pretrained(base, repo); m.eval()
    rows = []
    for c in REAL:
        enc = tok([chat(prompt_of(c["story"]))], return_tensors="pt").to(m.device)
        with torch.no_grad():
            g = m.generate(**enc, max_new_tokens=512, do_sample=False, pad_token_id=tok.eos_token_id)
        raw = tok.decode(g[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        case = parse_json(raw)
        gd = check(case, c["story"]) if case else {"ok": False, "problems": ["unreadable"]}
        try:
            rk = reckon(case).to_dict() if case else {"status": "invalid"}
        except Exception as e:
            rk = {"status": "invalid", "reasons": [str(e)]}
        rows.append({"id": c["id"], "raw": raw, "case": case, "gold_case": c["case"], "guard": gd["problems"],
                     "verdict": rk.get("verdict"), "last_day": rk.get("last_day"), "court_verdict": c["court_verdict"],
                     "court_last_day": c.get("court_last_day")})
        r = rows[-1]
        print(f"{name[:28]:28s} {c['id']} court {c['court_verdict']:7s} model {str(r['verdict']):7s} "
              f"{'agrees' if r['verdict'] == c['court_verdict'] else 'DIFFERS'} | guard: {'ok' if not r['guard'] else r['guard']}")
        print("   model:", json.dumps(case, ensure_ascii=False)[:600])
        print("   gold: ", json.dumps(c["case"], ensure_ascii=False)[:600])
    out[name] = rows
    base = m.unload()
json.dump(out, open("real_judgments_outputs.json", "w"), ensure_ascii=False, indent=1)
print("saved real_judgments_outputs.json")""")

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                   "kaggle": {"accelerator": "gpu", "isInternetEnabled": True}},
      "nbformat": 4, "nbformat_minor": 5}
OUT.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("wrote", OUT, len(cells), "cells")
