"""Pours the Kaggle head-to-head results into the repo in one step.

Usage: python eval/fill_results.py path/to/headtohead_results.json

Writes results/headtohead_results.json and results/headtohead_summary.md, and replaces the block between
<!-- HEADTOHEAD:START --> and <!-- HEADTOHEAD:END --> in README.md and in each model card with the same tables.
Every number is read from the file; nothing is typed by hand.
"""
import json, re, shutil, sys
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "Qwen3.5-4B base (untrained)"
LANGS = {"en": "English", "hi": "Hindi", "mr": "Marathi", "ta": "Tamil", "te": "Telugu", "kn": "Kannada", "bn": "Bengali"}


def wilson(p, n=299, z=1.96):
    p = round(p * n / 100) / n   # back to the exact count, so the interval matches results/hosted_ci.json
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100 * (c - h):.1f} to {100 * (c + h):.1f}"


def pv(p):
    return f"{p:.1e}" if p < 0.001 else f"{p:.3f}"


def build(d):
    R = d["results"]
    models = [k for k, v in R.items() if isinstance(v, dict) and "last_day" in v]
    trained = [m for m in models if m != BASE]
    best = max(trained, key=lambda m: R[m]["last_day"])
    out = ["### PARISIMA 4B on the 299-case benchmark (Kaggle T4, greedy decoding)", "",
           "| Model | Exact last day | 95% interval | Valid JSON | Right article | Dangerous errors | Seconds per case |",
           "|---|---|---|---|---|---|---|"]
    for m in models:
        s = R[m]
        out.append(f"| {m} | **{s['last_day']}%** | {wilson(s['last_day'])} | {s['json']}% | {s['article']}% | "
                   f"{s['analysis']['dangerous_errors']} | {s.get('seconds_per_case_T4', '')} |")
    out += ["", "Exact last day counts every case; an unparseable answer is wrong. Dangerous error: a later last day than the law gives, or \"in time\" when the case is late.", ""]
    hosted = sorted(d.get("baseline", {}).items(), key=lambda x: -x[1]["last_day"])
    if hosted:
        out += ["### Against the 9 hosted models (same 299 cases, same scorer)", "", "| Rank | Model | Exact last day | 95% interval |", "|---|---|---|---|"]
        board = [(m, R[m]["last_day"], "4B, runs on a laptop") for m in models] + [(m, v["last_day"], "hosted API") for m, v in hosted]
        for i, (m, v, k) in enumerate(sorted(board, key=lambda x: -x[1]), 1):
            out.append(f"| {i} | {m} ({k}) | {v}% | {wilson(v)} |")
        out.append("")
    out += ["### Significance (exact McNemar test on the same cases)", "", "| Comparison | Only the first right | Only the second right | p |", "|---|---|---|---|"]
    for m in trained:
        for k, v in R[m].items():
            if k.startswith("mcnemar_vs_"):
                a = v.get("only_this_right", v.get("only_verified_right"))
                b = v.get("only_other_right", v.get("only_ablation_right"))
                other = k[len("mcnemar_vs_"):].replace("verified_1390", "PARISIMA 4B, verified 1,390")
                first, second = (other, m) if "only_verified_right" in v else (m, other)
                out.append(f"| {first} vs {second} | {a} | {b} | {pv(v['p'])} |")
    out += ["", f"### {best}: exact last day by language", "", "| " + " | ".join(LANGS[l] for l in sorted(R[best]["last_day_by_lang"])) + " |",
            "|" + "---|" * len(R[best]["last_day_by_lang"]),
            "| " + " | ".join(f"{v}%" for _, v in sorted(R[best]["last_day_by_lang"].items())) + " |", ""]
    out += ["### Grounding guard on the trained models", "", "| Model | Wrong deadlines (before -> after) | Dangerous (before -> after) | A given deadline is right | Correct deadlines held back |", "|---|---|---|---|---|"]
    for m in models:
        g = R[m].get("guard", {})
        if g:
            out.append(f"| {m} | {g['wrong_deadlines']} -> {g['wrong_deadlines_after_guard']} | {g['dangerous']} -> {g['dangerous_after_guard']} | "
                       f"{g['deadline_right_%']}% -> {g['deadline_right_after_guard_%']}% | {g.get('right_blocked', 0)} |")
    out.append("")
    sc = R[best].get("self_consistency")
    if sc:
        out += [f"### {best}: answer only when it is sure (4 extra samples per case)", "", "| Rule | Deadlines given | Coverage | Right when given | Later than the law |", "|---|---|---|---|---|"]
        out += [f"| {r['rule']} | {r['deadlines_given']} | {r['coverage_%']}% | {r['right_when_given_%']}% | {r['later_than_the_law']} |" for r in sc]
        out.append("")
    for key, title, a, b in (("robustness_distractor", "Robustness: one irrelevant dated sentence added (129 English accounts)", "clean", "with_distractor"),
                             ("metamorphic_date_shift", "Metamorphic test: every date moved (15 accounts per language)", "original_dates_%", "shifted_dates_%")):
        if R.get(key):
            out += [f"### {title}", "", "| Model | Before | After |", "|---|---|---|"]
            out += [f"| {m} | {v[a]}% | {v[b]}% |" for m, v in R[key].items()]
            out.append("")
    rj = ROOT / "results/real_judgments.json"
    if rj.exists():
        names = {"base-4b": BASE, "parisima-1390": "PARISIMA 4B, verified 1,390", "parisima-1927": "PARISIMA 4B, verified 1,927",
                 "parisima-1927-q4": "PARISIMA 4B, verified 1,927, 4-bit GGUF on a CPU",
                 "ablation-adaptive-data": "Ablation: Adaptive Data rewrites"}
        out += ["### Real judgments: 23 accounts written from Supreme Court and Delhi court cases, never trained on",
                "", "Scored by `eval/real_judgments_score.py`; every answer, account by account, is in [`results/real_judgments.md`](results/real_judgments.md).", "",
                "| Model | Verdict agrees with the court | Exact last day | Right article | Held back by the guard | Wrong deadlines let through |", "|---|---|---|---|---|---|"]
        for k, v in json.loads(rj.read_text()).items():
            t = v["summary"]; n = t["n"]
            out.append(f"| {names.get(k, k)} | {t['verdict']} of {n} ({t['verdict_ci95'][0]} to {t['verdict_ci95'][1]}) | {t['last_day']} of {n} | "
                       f"{t['article']} of {n} | {n - t['deadlines_given']} | {t['wrong_given']} |")
        out.append("")
    elif R.get("real_cases"):
        out += ["### Real judgments (8 accounts written from Supreme Court and Delhi High Court cases)", "", "| Model | Agrees with the court | Guard asked to confirm | Wrong and not caught |", "|---|---|---|---|"]
        out += [f"| {m} | {v['agree']} of {v['n']} | {v.get('guard_asks', '')} | {v.get('wrong_and_not_caught', '')} |" for m, v in R["real_cases"].items()]
        out.append("")
    return "\n".join(out), best


def replace_block(path, block):
    s = path.read_text(encoding="utf-8")
    if path.name.endswith("_hf.md") or (path.name != "README.md" and "<!-- HEADTOHEAD:START -->" not in s):
        return   # a card written without the full tables keeps its own summary
    marked = "<!-- HEADTOHEAD:START -->\n" + block + "\n<!-- HEADTOHEAD:END -->"
    if "<!-- HEADTOHEAD:START -->" in s:
        s = re.sub(r"<!-- HEADTOHEAD:START -->.*?<!-- HEADTOHEAD:END -->", lambda _: marked, s, flags=re.S)
    else:
        s = s.rstrip() + "\n\n## Head-to-head results\n\n" + marked + "\n"
    path.write_text(s, encoding="utf-8")


def main():
    src = Path(sys.argv[1])
    d = json.load(open(src))
    block, best = build(d)
    if src.resolve() != (ROOT / "results/headtohead_results.json").resolve():
        shutil.copy(src, ROOT / "results/headtohead_results.json")
    (ROOT / "results/headtohead_summary.md").write_text("# Head-to-head results\n\n" + block + "\n", encoding="utf-8")
    for p in [ROOT / "README.md", *sorted((ROOT / "model_cards").glob("*.md"))]:
        replace_block(p, block)
    print(block)
    print(f"\nbest trained model: {best}")


if __name__ == "__main__":
    main()
