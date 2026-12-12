import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})

models = [("DeepSeek V4 Flash + engine", 58.2), ("Qwen3.5 397B", 49.8),
          ("Nemotron SEA-LION 120B", 44.1), ("Gemma 4 31B", 39.1), ("GLM 5.3 Flash", 38.1),
          ("Qwen SEA-LION v5 397B", 36.8), ("GLM 5.2", 26.8), ("Gemma 4 26B", 18.1), ("Qwen3.8 27B", 5.7)]
wins = [("Verified data, 1,390 rows", 68.6, BLUE), ("Verified data, 1,927 rows", 65.9, BLUE),
        ("Invent data, 2,000 rows", 1.9, ORANGE)]

fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor="white")
fig.text(0.06, 0.955, "PARISIMA", fontsize=30, weight="bold", color=INK)
fig.text(0.06, 0.925, "Limitation deadlines for Indian civil cases, in 7 languages", fontsize=17, color=INK2)

ax1 = fig.add_axes([0.40, 0.50, 0.53, 0.33])
fig.text(0.06, 0.875, "How often do 9 large hosted models get the exact last day right?", fontsize=17, weight="bold")
fig.text(0.06, 0.852, "299 test cases, best of two modes per model", fontsize=13, color=INK2)
names = [m[0] for m in models][::-1]; vals = [m[1] for m in models][::-1]
bars = ax1.barh(names, vals, color=BLUE, height=0.62, edgecolor="white", linewidth=2)
for b, v in zip(bars, vals):
    ax1.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=13, color=INK)
ax1.set_xlim(0, 100); ax1.set_xticks([0, 25, 50, 75, 100]); ax1.set_xticklabels(["0", "25", "50", "75", "100%"])
ax1.grid(axis="x", color=GRID, linewidth=1); ax1.set_axisbelow(True)
for s in ["top", "right", "left"]: ax1.spines[s].set_visible(False)
ax1.spines["bottom"].set_color(BASE); ax1.tick_params(axis="y", length=0)

ax2 = fig.add_axes([0.40, 0.17, 0.53, 0.19])
fig.text(0.06, 0.415, "Same 4B model, same training system, different data", fontsize=17, weight="bold")
fig.text(0.06, 0.392, "Adaption AutoScientist best win rate, Qwen3.5-4B", fontsize=13, color=INK2)
n2 = [w[0] for w in wins][::-1]; v2 = [w[1] for w in wins][::-1]; c2 = [w[2] for w in wins][::-1]
bars2 = ax2.barh(n2, v2, color=c2, height=0.6, edgecolor="white", linewidth=2)
for b, v in zip(bars2, v2):
    ax2.text(v + 1.2, b.get_y() + b.get_height() / 2, f"{v:.1f}%", va="center", fontsize=14, weight="bold", color=INK)
ax2.set_xlim(0, 100); ax2.set_xticks([0, 25, 50, 75, 100]); ax2.set_xticklabels(["0", "25", "50", "75", "100%"])
ax2.grid(axis="x", color=GRID, linewidth=1); ax2.set_axisbelow(True)
for s in ["top", "right", "left"]: ax2.spines[s].set_visible(False)
ax2.spines["bottom"].set_color(BASE); ax2.tick_params(axis="y", length=0)

fig.text(0.06, 0.095, "Every training label is computed and checked by a rule engine, not guessed by a model.",
         fontsize=13.5, color=INK)
fig.text(0.06, 0.07, "Win rates are each measured on that model's own held-out split, so they are not a head-to-head.",
         fontsize=11.5, color=INK2)
fig.text(0.06, 0.035, "Built on Adaption for the Adaptive Intelligence Challenge  |  Srija Malhar", fontsize=12, color=INK2)
fig.savefig("/home/claude/parisima/linkedin/PARISIMA results card.png", dpi=100, facecolor="white")
print("ok")
