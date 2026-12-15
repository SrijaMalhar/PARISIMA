"""95% confidence intervals for every hosted model on the 299 test cases, recomputed from the raw answers.

Each model's exact-last-day score is recomputed from results/baseline_answers_299x18.jsonl with the same judge as
eval/analyze.py, checked against the published percentage, and given a Wilson 95% interval, the same interval used
for the 4B models in the head-to-head notebook. Paired exact McNemar tests against the trained reader are in
results/headtohead_summary.md.

  python eval/hosted_ci.py      -> results/hosted_ci.json and a Markdown table on stdout
"""
import json, math, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from analyze import judge

NAMES = {"deepseek-v4-flash": "DeepSeek V4 Flash", "qwen3.5-397b": "Qwen3.5-397B",
         "nemotron-SEA-LION-v4.8-120b-a12b": "Nemotron SEA-LION 120B", "gemma-4-31b-it": "Gemma-4-31B",
         "glm-5.3-flash": "GLM-5.3-flash", "qwen-SEA-LION-v5-397b-a17b-plus": "Qwen SEA-LION v5 397B",
         "glm-5.2": "GLM-5.2", "gemma-4-26b-a4b-it": "Gemma-4-26B", "qwen3.8-27b": "Qwen3.8-27B"}


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)


def main():
    gold = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8")}
    ids = json.load(open(ROOT / "data/test_ids_299.json"))
    by = defaultdict(dict)
    for l in open(ROOT / "results/baseline_answers_299x18.jsonl", encoding="utf-8"):
        r = json.loads(l); by[(r["model"], r["kind"])][r["case_id"]] = r.get("text") or ""
    published = {(r["model"], r["kind"]): r["last_day"] for r in json.load(open(ROOT / "results/baseline_bench299.json"))}
    out = {}
    for (m, kind), d in by.items():
        k = sum(judge(kind, d.get(i, ""), gold[i])["last_day_ok"] for i in ids)
        pct = round(100 * k / len(ids), 1)
        if (m, kind) in published and abs(published[(m, kind)] - pct) > 0.05:
            raise SystemExit(f"{m} {kind}: recomputed {pct} but published {published[(m, kind)]}")
        out[f"{m}|{kind}"] = {"model": m, "mode": kind, "right": k, "n": len(ids), "pct": pct, "ci95": wilson(k, len(ids))}
    (ROOT / "results/hosted_ci.json").write_text(json.dumps(out, indent=1))
    best = {}
    for v in out.values():
        if v["model"] not in best or v["right"] > best[v["model"]]["right"]:
            best[v["model"]] = v
    print("| Model | Best mode | Exact last day | 95% interval |\n|---|---|---|---|")
    for v in sorted(best.values(), key=lambda v: -v["right"]):
        print(f"| {NAMES.get(v['model'], v['model'])} | {v['mode']} | {v['pct']}% ({v['right']} of {v['n']}) | {v['ci95'][0]} to {v['ci95'][1]} |")


if __name__ == "__main__":
    main()
