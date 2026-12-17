"""Draws assets/adaptive_data.png from results/adaptive_data_audit.json and the measured model scores.

Left: the judge and the law disagree. Right: where in the 1,927 verified rows Adaptive Data's rewrites changed the
legal outcome, article by article (checked by the Reckoner, row by row).
  python assets/src/adaptive_data_chart.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
audit = json.loads((ROOT / "results/adaptive_data_audit.json").read_text())["1,927"]

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "Inter", "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})

# Measured: AutoScientist judge win rate vs base (124 held-out rows each) and exact last day on the 299 test cases.
judge = {"verified": 68.5, "rewrites": 89.1}
law = {"verified": 94.3, "rewrites": 50.2}

fig = plt.figure(figsize=(14, 7), dpi=200)
gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.25], wspace=0.55, left=0.05, right=0.95, top=0.76, bottom=0.165)
fig.suptitle("An AI judge preferred Adaptive Data's rewrites. The Reckoner showed a third of them changed the legal answer.",
             x=0.05, y=0.965, ha="left", fontsize=15, fontweight="semibold")
fig.text(0.05, 0.905, "Same 1,390 cases, two training sets: the engine-verified answers, or Adaptive Data's rewrites of them. "
         "The Reckoner checks every rewrite exactly.", ha="left", fontsize=11, color=INK2)


def bar(ax, x, h, color, w=0.34):
    ax.add_patch(FancyBboxPatch((x - w / 2, 0), w, h, boxstyle="round,pad=0,rounding_size=0.04",
                                mutation_aspect=40, fc=color, ec="white", lw=2))


ax = fig.add_subplot(gs[0])
groups = ["AI judge's win rate\nvs base model", "Exact last day,\n299 test cases"]
for i, (vals) in enumerate([judge, law]):
    for j, (k, c) in enumerate((("verified", BLUE), ("rewrites", ORANGE))):
        x = i + (j - 0.5) * 0.38
        bar(ax, x, vals[k], c)
        ax.text(x, vals[k] + 2, f"{vals[k]:.1f}%", ha="center", va="bottom", fontsize=12, fontweight="semibold")
ax.set_xlim(-0.6, 1.6); ax.set_ylim(0, 108)
ax.set_xticks([0, 1], groups)
ax.set_yticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"])
ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#bbbbbb")
ax.tick_params(length=0)
ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=BLUE), plt.Rectangle((0, 0), 1, 1, fc=ORANGE)],
          labels=["Trained on verified answers", "Trained on Adaptive Data rewrites"], loc="upper left",
          bbox_to_anchor=(0, 1.16), ncol=1, frameon=False, fontsize=10.5)

ax2 = fig.add_subplot(gs[1])
rows = sorted(((a, v["rows"], v.get("outcome_changed", 0)) for a, v in audit["by_article"].items()), key=lambda t: t[2] / t[1])
names = {"116(a)": "116(a) appeal to High Court", "116(b)": "116(b) appeal, other court", "113": "113 residuary suit",
         "14": "14 price of goods", "22": "22 deposit", "18": "18 price of work", "54": "54 specific performance",
         "123": "123 set aside ex parte decree", "52": "52 arrears of rent", "15": "15 goods on credit",
         "137": "137 any other application", "21": "21 money lent", "59": "59 cancel a deed", "19": "19 money lent, acknowledged",
         "55": "55 breach of contract", "65": "65 possession by title"}
for i, (a, n, ch) in enumerate(rows):
    pct = 100 * ch / n
    ax2.barh(i, pct, height=0.62, color=ORANGE, edgecolor="white", linewidth=1)
    ax2.text(pct + 1.2, i, f"{pct:.0f}%  ({ch} of {n})", va="center", fontsize=9.5, color=INK)
ax2.set_yticks(range(len(rows)), [names.get(a, a) for a, _, _ in rows], fontsize=9.5)
ax2.set_xlim(0, 112); ax2.set_xticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"])
ax2.grid(axis="x", color=GRID, lw=0.8); ax2.set_axisbelow(True)
for s in ("top", "right", "left"): ax2.spines[s].set_visible(False)
ax2.spines["bottom"].set_color("#bbbbbb"); ax2.tick_params(length=0)
tot = audit["legal_outcome_changed"]; n_all = audit["rows"]
ax2.set_title(f"Where the rewrites changed the legal outcome, 1,927-row set\n{tot:,} of {n_all:,} rows ({100 * tot / n_all:.1f}%), by Schedule article",
              loc="left", fontsize=12.5, pad=14, color=INK)
fig.text(0.05, 0.02, "Legal outcome = the Reckoner's status, verdict and last day from the case file. Judge: Gemini 3.1 Pro in Adaption AutoScientist, "
         "124 held-out rows per run.\nExact last day: Kaggle T4 head-to-head on the 299 held-out cases. Row-level data: results/adaptive_data_audit.json, tools/adaptive_data_audit.py.",
         fontsize=8.5, color=INK2)
out = ROOT / "assets/adaptive_data.png"
fig.savefig(out, facecolor="white")
print("wrote", out)
