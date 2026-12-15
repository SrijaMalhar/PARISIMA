"""Run a PARISIMA reader on the client accounts written from real judgments and save its raw answers.

Same prompt, chat template and greedy decoding as the Kaggle notebooks, so the answers are comparable with
every other number in the repo. Works on a CPU (slow but exact) or a GPU.

  python eval/real_judgments_run.py --name parisima-1927 --adapter Srija9632/adaption_indian_civil_dispute_extract
  python eval/real_judgments_run.py --name base-4b
Answers go to results/real_judgments/answers_<name>.json and are scored by eval/real_judgments_score.py.
A run that stops can be restarted: accounts already answered are kept.
"""
import argparse, json, os, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prompts import READER_INSTRUCTIONS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--base", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--adapter", default=None, help="LoRA adapter repo or folder; leave out for the untrained base")
    ap.add_argument("--accounts", default=str(ROOT / "data/real_accounts.jsonl"))
    ap.add_argument("--threads", type=int, default=os.cpu_count())
    a = ap.parse_args()

    import torch, transformers
    torch.set_num_threads(a.threads)
    rows = [json.loads(l) for l in open(a.accounts, encoding="utf-8") if l.strip()]
    out_dir = ROOT / "results/real_judgments"; out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"answers_{a.name}.json"
    done = json.loads(out_path.read_text()) if out_path.exists() else {}

    gpu = torch.cuda.is_available()
    dtype = torch.bfloat16 if (not gpu or torch.cuda.is_bf16_supported()) else torch.float16
    # The adapters were trained on this class; AutoModelForCausalLM names the layers differently and PEFT attaches nothing.
    Cls = getattr(transformers, "Qwen3_5ForConditionalGeneration", None) or transformers.AutoModelForImageTextToText
    tok = transformers.AutoTokenizer.from_pretrained(a.base)
    model = Cls.from_pretrained(a.base, dtype=dtype, device_map="auto" if gpu else "cpu")
    if a.adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, a.adapter)
        n_lora = sum(1 for n, _ in model.named_parameters() if "lora_B" in n)
        if n_lora == 0:
            raise SystemExit("No LoRA layers attached: wrong model class or wrong adapter.")
        print(f"adapter attached to {n_lora} layers")
    model.eval()

    for i, r in enumerate(rows):
        if r["id"] in done:
            continue
        msgs = [{"role": "user", "content": READER_INSTRUCTIONS + "\n\nClient's account:\n" + r["story"]}]
        text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        enc = tok(text, return_tensors="pt").to(model.device)
        t0 = time.time()
        with torch.no_grad():
            g = model.generate(**enc, max_new_tokens=512, do_sample=False, pad_token_id=tok.pad_token_id or tok.eos_token_id)
        ans = tok.decode(g[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        done[r["id"]] = {"answer": ans, "seconds": round(time.time() - t0, 1)}
        out_path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{i + 1}/{len(rows)}] {r['id']} {time.time() - t0:.0f}s", flush=True)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
