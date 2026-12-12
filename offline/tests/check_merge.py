import torch, transformers
from peft import PeftModel
torch.manual_seed(1)
ids = torch.randint(3, 1000, (1, 24))
C = transformers.Qwen3_5ForConditionalGeneration
peft_model = PeftModel.from_pretrained(C.from_pretrained("tiny_base", dtype=torch.float32), "tiny_adapter").eval()
merged = C.from_pretrained("tiny_merged", dtype=torch.float32).eval()
base = C.from_pretrained("tiny_base", dtype=torch.float32).eval()
with torch.no_grad():
    a, b, c = (m(input_ids=ids).logits for m in (peft_model, merged, base))
print("max |unmerged LoRA - merged| =", (a - b).abs().max().item())
print("max |merged - base|          =", (b - c).abs().max().item())
g = merged.generate(ids, max_new_tokens=12, do_sample=False)
print("greedy tokens:", g[0, 24:].tolist())
open("hf_greedy.txt", "w").write(" ".join(map(str, ids[0].tolist())) + "\n" + " ".join(map(str, g[0, 24:].tolist())))
