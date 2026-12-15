"""Score a GGUF build of the reader on a CPU through llama.cpp, with the exact prompt of the offline CLI.

Start a server first, for example:
  llama-server -m parisima-reader-4b-Q4_K_M.gguf -c 4096 -t 4 --port 8080
then:
  python eval/gguf_eval.py --name parisima-1927-q4 --set real      # 23 real-judgment accounts
  python eval/gguf_eval.py --name parisima-1927-q4 --set pilot49   # the 49-account offline pilot (7 per language)
  python eval/gguf_eval.py --name parisima-1927-q4 --set bench299  # all 299 test cases
  python eval/gguf_eval.py --name parisima-1927-q4 --set hard300   # PARISIMA-Bench Hard, downloaded with a pinned sha256
Answers are saved as they come (a stopped run resumes). Real-judgment answers go where eval/real_judgments_score.py
reads them; the other sets are scored here with the same judge as every other table (eval/analyze.py).
"""
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval"), str(ROOT / "offline")]
from parisima_offline import read_case
from guard import check


HARD_URL = "https://huggingface.co/datasets/Srija9632/parisima-bench/resolve/main/hard/hard_test_300.jsonl"
HARD_SHA256 = "5b15428876fc799d6745fb151eb3029eddd9db89766b2fd05c0875756dc2c32e"


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5
    return round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--set", choices=["real", "pilot49", "bench299", "hard300"], required=True)
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    a = ap.parse_args()

    if a.set == "real":
        rows = [json.loads(l) for l in open(ROOT / "data/real_accounts.jsonl", encoding="utf-8")]
        out = ROOT / f"results/real_judgments/answers_{a.name}.json"
    elif a.set == "hard300":
        import hashlib, urllib.request
        raw = urllib.request.urlopen(HARD_URL).read()
        assert hashlib.sha256(raw).hexdigest() == HARD_SHA256, "hard_test_300.jsonl does not match its pinned sha256"
        rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
        out = ROOT / f"results/gguf/answers_{a.name}_{a.set}.json"
    else:
        test = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")}
        ids = json.load(open(ROOT / "results/offline_results.json"))["case_ids"] if a.set == "pilot49" else list(test)
        rows = [test[i] for i in ids]
        out = ROOT / f"results/gguf/answers_{a.name}_{a.set}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = json.loads(out.read_text()) if out.exists() else {}
    for i, r in enumerate(rows):
        if r["id"] in done:
            continue
        t0 = time.time()
        text, timings = read_case(r["story"], "llama", a.url, None)
        done[r["id"]] = {"answer": text, "seconds": round(time.time() - t0, 1)}
        out.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"[{i + 1}/{len(rows)}] {r['id']} {time.time() - t0:.0f}s", flush=True)

    if a.set != "real":
        from analyze import judge
        gold = {r["id"]: r for r in rows} if a.set == "hard300" else \
            {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8")}
        js = [judge("reader", done[r["id"]]["answer"], gold[r["id"]]) for r in rows]
        k = sum(j["last_day_ok"] for j in js); n = len(js)
        # The grounding guard: a deadline reaches the lawyer only if the case file passes the guard and the engine gives one.
        from analyze import parse_json
        given = right = wrong = danger = held_right = 0
        for r, j in zip(rows, js):
            o = parse_json(done[r["id"]]["answer"])
            ok = o is not None and check(o, r["story"])["ok"]
            deadline = j["last_day"] is not None and j["verdict"] not in (None, "ask")
            if ok and deadline:
                given += 1; right += j["last_day_ok"]; wrong += not j["last_day_ok"]; danger += bool(j.get("dangerous"))
            elif deadline and j["last_day_ok"]:
                held_right += 1
        summ = {"name": a.name, "set": a.set, "n": n, "exact_last_day": k, "pct": round(100 * k / n, 1), "ci95": wilson(k, n),
                "dangerous_errors": sum(bool(j.get("dangerous")) for j in js),
                "guard": {"deadlines_given": given, "right": right, "wrong": wrong, "dangerous": danger,
                          "correct_deadlines_held_back": held_right},
                "seconds_per_case": round(sum(done[r["id"]]["seconds"] for r in rows) / n, 1)}
        (out.parent / f"summary_{a.name}_{a.set}.json").write_text(json.dumps(summ, indent=1))
        print(json.dumps(summ))


if __name__ == "__main__":
    main()
