"""Runs every cell of the head-to-head notebook on CPU with a stand-in model, to catch runtime errors before Kaggle."""
import json, sys, os, hashlib, re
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
        for text in TOK.last:
            story = text.split("Client's account:\n")[1].split("<|im_end|>")[0]
            h = int(hashlib.md5((self.name + story).encode()).hexdigest(), 16) % 100
            case = None
            for k, v in GOLD.items():
                if k.strip() == story.strip(): case = v; break
            good = {"base": 25, "fake/ablation": 55}.get(self.name, 80)
            if case is None: s = "not json"
            elif h < good: s = json.dumps(case)
            else: s = json.dumps(dict(case, article="113")) if h % 2 else "Sorry"
            REG.append(s); outs.append(len(REG) - 1)
        return torch.cat([input_ids, torch.tensor(outs).unsqueeze(1)], 1)
BASE = FakeModel("base")
transformers.AutoTokenizer.from_pretrained = staticmethod(lambda *a, **k: TOK)
transformers.Qwen3_5ForConditionalGeneration.from_pretrained = staticmethod(lambda *a, **k: BASE)
peft.PeftModel.from_pretrained = staticmethod(lambda base, repo, **k: FakeModel(repo))
ns = {"__name__": "__main__"}
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
    if src.startswith("!pip"): continue
    if src.startswith("%%writefile"):
        name, body = src.split("\n", 1); open(name.split()[1], "w").write(body); continue
    if i == 6:
        src = src.replace('ABLATION_HF = ""', 'ABLATION_HF = "fake/ablation"')
    exec(compile(src, f"cell{i}", "exec"), ns)
    if i == 6:
        for r in ns["rows"]: GOLD[r["story"]] = r["case"]
    print(f"--- cell {i} ok")
print("SMOKE RUN COMPLETE; result keys:", list(ns["results"].keys()))
