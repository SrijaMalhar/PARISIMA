"""Runs every cell of the head-to-head notebook on CPU with a stand-in model, to catch runtime errors before Kaggle."""
import json, sys, os, hashlib, re
sys.path.insert(0, os.getcwd())
import matplotlib; matplotlib.use("Agg")
import torch, transformers, peft
nb = json.load(open(sys.argv[1]))
REG = []                       # decoded strings, indexed by fake token id
GOLD = {}                      # story -> gold case
class Enc(dict):
    def to(self, *_): return self
class FakeTok:
    padding_side = "left"; pad_token = "<pad>"; eos_token = "<eos>"; pad_token_id = 0
    def apply_chat_template(self, msgs, tokenize=False, add_generation_prompt=True, **kw):
        return "<|im_start|>user\n" + msgs[0]["content"] + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    def __call__(self, texts, return_tensors=None, padding=None):
        self.last = list(texts)
        return Enc(input_ids=torch.zeros((len(texts), 1), dtype=torch.long))
    def decode(self, t, skip_special_tokens=True):
        return REG[int(t[0])]
    def batch_decode(self, t, skip_special_tokens=True):
        return [REG[int(i)] for i in t[:, 0]]
TOK = FakeTok()
class FakeModel:
    device = "cpu"
    def __init__(self, name): self.name = name
    def eval(self): return self
    def unload(self): return BASE
    def named_parameters(self):
        return [("m.lora_B.default.weight", torch.ones(2, 2))] if self.name != "base" else []
    def parameters(self):
        return [p for _, p in self.named_parameters()]
    def generate(self, input_ids=None, **kw):
        outs = []
        k = kw.get("num_return_sequences", 1)
        for text in [x for x in TOK.last for _ in range(k)]:
            story = text.split("Client's account:\n")[1].split("<|im_end|>")[0]
            h = int(hashlib.md5((self.name + story + str(len(REG) if kw.get("do_sample") else "")).encode()).hexdigest(), 16) % 100
            case = None
            case = GOLD.get(story) or next((v for kk, v in GOLD.items() if kk.strip() == story.strip()), None)
            good = {"base": 25, "fake/ablation": 55}.get(self.name, 80)
            if case is None: s = "not json"
            elif self.name == "fake/ablation" and case.get("article") == "116(b)" and h % 3 == 0: s = json.dumps(dict(case, article="116(a)"))
            elif h < good: s = json.dumps(case)
            else: s = json.dumps(dict(case, article="113")) if h % 2 else "Sorry"
            REG.append(s); outs.append(len(REG) - 1)
        return torch.cat([input_ids.repeat_interleave(k, 0), torch.tensor(outs).unsqueeze(1)], 1)
BASE = FakeModel("base")
transformers.AutoTokenizer.from_pretrained = staticmethod(lambda *a, **k: TOK)
transformers.Qwen3_5ForConditionalGeneration.from_pretrained = staticmethod(lambda *a, **k: BASE)
peft.PeftModel.from_pretrained = staticmethod(lambda base, repo, **k: FakeModel(repo))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for l in open(os.path.join(ROOT, "data/test_shifted.jsonl"), encoding="utf-8"):
    x = json.loads(l); GOLD[x["story"]] = x["case"]
for c in json.load(open(os.path.join(ROOT, "data/real_cases_v1.json"))):
    if c.get("account") and c.get("case"): GOLD[c["account"]] = c["case"]
ns = {"__name__": "__main__"}
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
    if src.startswith("!pip"): continue
    if src.startswith("%%writefile"):
        name, body = src.split("\n", 1); open(name.split()[1], "w").write(body); continue
    src = src.replace('ABLATION_HF = ""', 'ABLATION_HF = "fake/ablation"')
    exec(compile(src, f"cell{i}", "exec"), ns)
    if "rows" in ns and not ns.get("_gold_loaded"):
        for r in ns["rows"]: GOLD[r["story"]] = r["case"]
        ns["_gold_loaded"] = True
    print(f"--- cell {i} ok")
print("SMOKE RUN COMPLETE; result keys:", list(ns["results"].keys()))
