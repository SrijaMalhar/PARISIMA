"""Run the 299 PARISIMA-Bench accounts through an Adaption model or self-improving stack, saving after every answer.

  export ADAPTION_API_KEY=...            # never commit it
  python eval/stack_run.py --model stack/deepseek-v4-flash-1 --out results/stack_answers_299.json
  python eval/stack_run.py --model deepseek-v4-flash         --out results/stack_answers_299.json
  python eval/stack_eval.py results/stack_answers_299.json

Same reader prompt as everywhere else (prompts.READER_INSTRUCTIONS + the account), Adaption's /responses endpoint,
low reasoning effort. The output file maps model -> case id -> {"txt", "seconds", "output_tokens"}; a rerun skips
answers already saved, so an interrupted run resumes.
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import threading
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from prompts import READER_INSTRUCTIONS  # noqa: E402

URL = "https://api.prod.adaptionlabs.ai/api/v1/responses"


def ask(model, text, key, max_tokens):
    body = json.dumps({"model": model, "input": text, "reasoning": {"effort": "low"}, "max_output_tokens": max_tokens}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        j = json.loads(r.read().decode())
    txt = j.get("output_text") or "".join(c.get("text", "") for o in j.get("output", []) if o.get("type") == "message"
                                          for c in o.get("content", []))
    return txt, (j.get("usage") or {}).get("output_tokens")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "stack_answers_299.json"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-tokens", type=int, default=10000)
    a = ap.parse_args()
    key = os.environ["ADAPTION_API_KEY"]
    rows = [json.loads(l) for l in open(os.path.join(ROOT, "data", "test_299.jsonl"), encoding="utf-8")]
    data = json.load(open(a.out)) if os.path.exists(a.out) else {}
    done = data.setdefault(a.model, {})
    todo = [r for r in rows if not (done.get(r["id"]) or {}).get("txt")]
    lock = threading.Lock()

    def one(r):
        t = time.time()
        for attempt in range(3):
            try:
                txt, out = ask(a.model, READER_INSTRUCTIONS + "\n\nClient's account:\n" + r["story"], key, a.max_tokens)
                if txt:
                    break
            except Exception as e:  # noqa: BLE001
                txt, out = "", None
                print(r["id"], "retry", attempt, e, flush=True)
                time.sleep(5 * (attempt + 1))
        with lock:
            done[r["id"]] = {"txt": txt, "seconds": round(time.time() - t, 1), "output_tokens": out}
            json.dump(data, open(a.out + ".tmp", "w"), ensure_ascii=False)
            os.replace(a.out + ".tmp", a.out)
            print(f"{a.model}: {sum(bool(v.get('txt')) for v in done.values())}/{len(rows)}", flush=True)

    with cf.ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(one, todo))


if __name__ == "__main__":
    main()
