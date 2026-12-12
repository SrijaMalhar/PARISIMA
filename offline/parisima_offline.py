"""PARISIMA offline: compute a limitation deadline on your own computer. Nothing leaves the machine.

The quantized PARISIMA reader (a GGUF file) runs locally in llama.cpp or Ollama and turns the client's account
into a case-file JSON. The Reckoner (reckoner.py, pure Python) then computes the last day and the verdict.
This script needs only the Python standard library.

Start a local model server first (pick one):
  llama-server -m parisima-reader-4b-Q4_K_M.gguf -c 4096 --port 8080
  ollama create parisima -f offline/Modelfile     (then Ollama listens on port 11434)

Then:
  python offline/parisima_offline.py --file account.txt
  python offline/parisima_offline.py --text "On 12-03-2021 I lent Ravi Rs 2 lakh ... Today is 05-11-2024."
  python offline/parisima_offline.py --file account.txt --backend ollama --model parisima
  python offline/parisima_offline.py --file account.txt --holidays court_holidays.txt --json
  python offline/parisima_offline.py --file account.txt --note            (a limitation note to keep on file)

Before any deadline is computed, the grounding guard (guard.py) checks the model's case file against the client's
own words: every date must appear in the account, the dates must be in a possible order, and the appeal court must
match. If a check fails, no deadline is given and the lawyer is asked to confirm the facts.

The output is a computation, not legal advice. A lawyer must check the case file before relying on it.
"""
import argparse, json, re, sys, time, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from reckoner import reckon  # noqa: E402
from guard import check  # noqa: E402
from note import limitation_note  # noqa: E402

READER_INSTRUCTIONS = (ROOT / "prompts.py").read_text(encoding="utf-8").split('READER_INSTRUCTIONS = """')[1].split('"""')[0]


def prompt_of(story):
    """The exact text the model was trained on."""
    return READER_INSTRUCTIONS + "\n\nClient's account:\n" + story.strip()


def chat_prompt(user_text):
    """Qwen3.5 chat format with thinking switched off, identical to apply_chat_template(..., enable_thinking=False)."""
    return "<|im_start|>user\n" + user_text.strip() + "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def post(url, payload, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def read_case(story, backend, url, model, timeout=600):
    p = chat_prompt(prompt_of(story))
    if backend == "llama":
        # Raw completion with the exact training prompt: no dependence on the server's chat-template support.
        out = post(url.rstrip("/") + "/completion",
                   {"prompt": p, "n_predict": 512, "temperature": 0, "top_k": 1, "cache_prompt": True, "stop": ["<|im_end|>"]}, timeout)
        return out.get("content", ""), out.get("timings", {})
    out = post(url.rstrip("/") + "/api/generate",
               {"model": model, "prompt": p, "raw": True, "stream": False,
                "options": {"temperature": 0, "top_k": 1, "num_predict": 512, "num_ctx": 4096, "stop": ["<|im_end|>"]}}, timeout)
    return out.get("response", ""), {"eval_count": out.get("eval_count"), "total_duration_s": (out.get("total_duration") or 0) / 1e9}


def parse_json(text):
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    m = re.search(r"\{.*\}", t, flags=re.S)
    if not m:
        return None
    try:
        o = json.loads(m.group(0))
        return o if isinstance(o, dict) else None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", help="text file with the client's account (any of the 7 languages)")
    src.add_argument("--text", help="the client's account as a string")
    ap.add_argument("--backend", choices=["llama", "ollama"], default="llama")
    ap.add_argument("--url", help="server URL (default http://127.0.0.1:8080 for llama, http://127.0.0.1:11434 for ollama)")
    ap.add_argument("--model", default="parisima", help="Ollama model name")
    ap.add_argument("--holidays", help="file with court holidays, one YYYY-MM-DD per line (Section 4)")
    ap.add_argument("--json", action="store_true", help="print one JSON object instead of a report")
    ap.add_argument("--note", action="store_true", help="print a lawyer-ready limitation note (Markdown)")
    ap.add_argument("--no-guard", action="store_true", help="skip the grounding guard (not recommended)")
    a = ap.parse_args()

    story = Path(a.file).read_text(encoding="utf-8") if a.file else a.text
    url = a.url or ("http://127.0.0.1:8080" if a.backend == "llama" else "http://127.0.0.1:11434")
    holidays = set()
    if a.holidays:
        holidays = {date.fromisoformat(l.strip()) for l in Path(a.holidays).read_text().splitlines() if l.strip()}

    t0 = time.time()
    try:
        raw, timings = read_case(story, a.backend, url, a.model)
    except OSError as e:
        sys.exit(f"Could not reach the local model server at {url} ({e}). Start llama-server or Ollama first.")
    seconds = round(time.time() - t0, 1)
    case = parse_json(raw)
    if case is None:
        result = {"status": "unreadable", "reasons": ["The model did not return a readable case file. Nothing was computed."]}
    else:
        g = {"ok": True, "problems": []} if a.no_guard else check(case, story)
        if not g["ok"]:
            # The model's case file does not match the client's words: give no deadline, ask the lawyer to confirm.
            result = {"status": "needs_confirmation", "reasons": g["problems"]}
        else:
            try:
                result = reckon(case, holidays).to_dict()
            except Exception as e:
                result = {"status": "invalid", "reasons": [f"The case file could not be computed: {e}"]}

    if a.note and case is not None:
        print(limitation_note(case, None if a.no_guard else story, holidays))
        print(f"\n(computed offline in {seconds} s)")
        return
    if a.json:
        print(json.dumps({"case_file": case, "result": result, "seconds": seconds, "timings": timings}, ensure_ascii=False, indent=1))
        return
    print("Case file read by the local model:")
    print(json.dumps(case, ensure_ascii=False, indent=1) if case else raw[:500])
    print("\nReckoner result:")
    st = result.get("status")
    if st == "decided":
        print(f"  Verdict: {result['verdict']}   Last day to file: {result['last_day']}   Margin: {result['margin_days']} days")
    elif st == "needs_confirmation":
        print("  No deadline given: the case file does not match the client's account. Confirm these facts first:")
    elif st == "ask":
        print("  Not enough facts to compute a deadline. Ask the client:")
        for q in result.get("questions", []):
            print("   -", q)
    else:
        print("  Status:", st)
    for r in result.get("reasons", []):
        print("   *", r)
    print(f"\nComputed offline in {seconds} s. Check the case file before relying on the result; this is not legal advice.")


if __name__ == "__main__":
    main()
