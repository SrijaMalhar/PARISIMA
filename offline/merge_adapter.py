"""Merge the PARISIMA LoRA adapter into Qwen3.5-4B and save a plain Hugging Face checkpoint.

The adapter was trained on Qwen3_5ForConditionalGeneration, so the base is loaded with that exact class.
A different class names the layers differently and PEFT would silently attach nothing. The script refuses
to save unless LoRA layers attached, carry non-zero weights, and actually changed a base weight.

Usage:
  python merge_adapter.py --adapter Srija9632/adaption_indian_civil_case_extraction --out /tmp/merged
"""
import argparse, json, time

import torch, transformers
from peft import PeftModel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16", "float32"])
    a = ap.parse_args()
    t0 = time.time()

    Cls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
    base = Cls.from_pretrained(a.base, dtype=getattr(torch, a.dtype), device_map="cpu", low_cpu_mem_usage=True)

    # Probe: the first q_proj in the language model. LoRA targets q_proj, so merging must change it.
    probe = next(n for n, _ in base.named_parameters() if n.endswith("self_attn.q_proj.weight") and "visual" not in n)
    before = dict(base.named_parameters())[probe].detach().float().clone()

    model = PeftModel.from_pretrained(base, a.adapter)
    lora_b = [(n, p.detach().float().norm().item()) for n, p in model.named_parameters() if "lora_B" in n]
    if not lora_b:
        raise SystemExit("No LoRA layers attached: wrong model class or wrong adapter.")
    if max(v for _, v in lora_b) == 0:
        raise SystemExit("LoRA B weights are all zero: the adapter is untrained.")
    visual = [n for n, _ in lora_b if "visual" in n]

    merged = model.merge_and_unload()
    after = dict(merged.named_parameters())[probe].detach().float()
    delta = (after - before).norm().item() / before.norm().item()
    if delta == 0:
        raise SystemExit("Merging changed nothing.")

    merged.save_pretrained(a.out, safe_serialization=True, max_shard_size="2GB")
    tok_src = None
    for src in (a.adapter, a.base):   # the adapter repo ships the tokenizer and chat template it was trained with
        try:
            transformers.AutoTokenizer.from_pretrained(src).save_pretrained(a.out)
            tok_src = src
            break
        except Exception as e:
            print(f"no tokenizer in {src}: {type(e).__name__}")
    if tok_src is None:
        print("WARNING: no tokenizer saved; llama.cpp conversion needs one")
    else:
        try:
            transformers.AutoProcessor.from_pretrained(tok_src).save_pretrained(a.out)
        except Exception as e:  # the text-only GGUF does not need the image processor
            print("processor not saved:", type(e).__name__)

    report = {"lora_layers": len(lora_b), "lora_layers_in_vision": len(visual),
              "max_lora_B_norm": round(max(v for _, v in lora_b), 4), "probe": probe,
              "relative_change_of_probe": round(delta, 6), "tokenizer_from": tok_src, "seconds": round(time.time() - t0, 1)}
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
