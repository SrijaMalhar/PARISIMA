"""Pour the CPU head-to-head into the README and the submission draft, so no number is typed by hand.

  python eval/cpu_merge.py <shard files...>      # writes results/cpu_headtohead.json
  python eval/fill_cpu_results.py                 # writes results/cpu_headtohead.md and fills the docs

README.md gets the table between <!-- CPU_H2H:START --> and <!-- CPU_H2H:END -->; docs/submission.md gets
[X] (trained), [Y] (base) and [p] (exact McNemar p) replaced.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pv(p):
    return f"{p:.1e}" if p < 0.001 else f"{p:.3f}"


def table(d):
    m = d["models"]
    order = [k for k in ("base", "trained") if k in m]
    name = {"base": "Qwen3.5-4B base, untrained", "trained": "PARISIMA reader (trained)"}
    lines = [f"Both as Q4_K_M GGUF in llama.cpp on a 4-thread Kaggle CPU, same prompt, greedy, 512 tokens, on the same {d['n_cases']} cases.", "",
             "| Model | Exact last day (95% CI) | Article | Valid JSON | Dangerous errors | Invented a deadline on an \"ask\" case | Right when the guard gives a deadline |",
             "|---|---|---|---|---|---|---|"]
    for k in order:
        x = m[k]
        ci = x["exact_last_day_ci95"]
        g = x["after_guard"]
        lines.append(f"| {name[k]} | **{x['exact_last_day_%']}%** ({ci[0]} to {ci[1]}) | {x['article_%']}% | {x['json_%']}% | "
                     f"{x['dangerous_errors']} | {x['invented_deadline_on_ask']} | {g['right']} of {g['deadlines_given']} ({g['right_when_given_%']}%) |")
    if "trained_vs_base" in d:
        t = d["trained_vs_base"]
        lines += ["", f"Case by case: the trained reader alone was right on {t['only_trained_right']} cases, the base alone on "
                  f"{t['only_base_right']}; exact McNemar p = {pv(t['mcnemar_exact_p'])} ({t['gain_points']:+} points)."]
    if "trained_vs_best_hosted" in d:
        h, b = d["trained_vs_best_hosted"], d["best_hosted_same_cases"]
        lines += [f"Against the best of 9 hosted models on the same cases ({b['model']}, {b['exact_last_day_%']}%): trained alone right on "
                  f"{h['only_trained_right']}, hosted alone on {h['only_hosted_right']}, McNemar p = {pv(h['mcnemar_exact_p'])}."]
    if "trained" in m:
        lines += ["", "| Language | Cases | Trained, exact last day (95% CI) |" + (" Base |" if "base" in m else ""),
                  "|---|---|---|" + ("---|" if "base" in m else "")]
        for lang, v in m["trained"]["by_language"].items():
            row = f"| {lang} | {v['n']} | {v['exact_%']}% ({v['ci95'][0]} to {v['ci95'][1]}) |"
            if "base" in m:
                row += f" {m['base']['by_language'][lang]['exact_%']}% |"
            lines.append(row)
    return "\n".join(lines)


def main():
    d = json.loads((ROOT / "results/cpu_headtohead.json").read_text())
    md = table(d)
    (ROOT / "results/cpu_headtohead.md").write_text("# Base vs trained on all 299 PARISIMA-Bench cases (CPU, GGUF)\n\n" + md + "\n")
    readme = (ROOT / "README.md").read_text()
    block = f"<!-- CPU_H2H:START -->\n{md}\n<!-- CPU_H2H:END -->"
    if "<!-- CPU_H2H:START -->" in readme:
        readme = re.sub(r"<!-- CPU_H2H:START -->.*?<!-- CPU_H2H:END -->", lambda _: block, readme, flags=re.S)
    else:
        readme = readme.replace("### Head-to-head on the 299 test cases\n", "### Head-to-head on the 299 test cases\n\n" + block + "\n\n", 1)
    (ROOT / "README.md").write_text(readme)
    m = d["models"]
    sub = (ROOT / "docs/submission.md").read_text()
    if "trained" in m:
        sub = sub.replace("[X]", str(m["trained"]["exact_last_day_%"]))
    if "base" in m:
        sub = sub.replace("[Y]", str(m["base"]["exact_last_day_%"]))
    if "trained_vs_base" in d:
        sub = sub.replace("[p]", pv(d["trained_vs_base"]["mcnemar_exact_p"]))
    (ROOT / "docs/submission.md").write_text(sub)
    print(md)


if __name__ == "__main__":
    main()
