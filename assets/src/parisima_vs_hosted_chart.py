"""Render PARISIMA 4B vs frontier hosted models chart (matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties, findSystemFonts

# Try Inter first, fall back to default sans
inter = None
for fp in findSystemFonts():
    if "Inter" in fp:
        inter = FontProperties(fname=fp)
        break
if inter is None:
    inter = FontProperties(family="sans-serif")

models = [
    "PARISIMA 4B\n(released, runs on CPU)",
    "DeepSeek V4.1 Flash\n(hosted API)",
    "GLM 5.3 Flash\n(hosted API)",
    "Gemma-4 26B-a4b-it\n(hosted API)",
]
metrics = ["Verdict agrees with the court", "Exact last day", "Right article"]
# rows: per metric, values per model
V = np.array([
    [8, 8, 2, 1],
    [4, 6, 2, 1],
    [12, 17, 9, 5],
])
# Colors: PARISIMA dark saffron (India legal), hosted light grey family
COLORS = ["#8B4513", "#4A6FA5", "#98B5D1", "#C8CBCF"]

fig, ax = plt.subplots(figsize=(12, 7), dpi=150)
fig.patch.set_facecolor("white")

y = np.arange(len(metrics))
bar_h = 0.19
offsets = np.array([-1.5, -0.5, 0.5, 1.5]) * bar_h

for i, m in enumerate(models):
    vals = V[:, i]
    bars = ax.barh(y + offsets[i], vals, height=bar_h, color=COLORS[i], label=m,
                   edgecolor="white", linewidth=0.7, zorder=3)
    for j, b in enumerate(bars):
        ax.text(b.get_width() + 0.25, b.get_y() + b.get_height()/2,
                f"{int(b.get_width())}", va="center", ha="left",
                fontproperties=inter, fontsize=10,
                color="#222" if i != 0 else "#8B4513", fontweight="bold" if i == 0 else "normal")

ax.set_yticks(y)
ax.set_yticklabels(metrics, fontproperties=inter, fontsize=12)
ax.invert_yaxis()
ax.set_xlim(0, 23)
ax.set_xticks(range(0, 24, 2))
ax.set_xlabel("accounts correct (of 23 real Indian court judgments)",
              fontproperties=inter, fontsize=11)
ax.set_title("PARISIMA 4B vs frontier hosted models on 23 real Indian court judgments",
             fontproperties=inter, fontsize=14, pad=18, loc="left", weight="bold")
ax.text(0, -0.9, "18 Dec 2026 refresh — same prompt, same scorer, same 23 accounts; PARISIMA runs locally on a 4-thread CPU",
        fontproperties=inter, fontsize=10, color="#555", transform=ax.get_xaxis_transform())
ax.grid(True, axis="x", color="#eee", zorder=0)
ax.set_axisbelow(True)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_color("#ccc")
ax.spines["bottom"].set_color("#ccc")
ax.tick_params(colors="#555")

leg = ax.legend(loc="upper center", frameon=False, fontsize=10, prop=inter,
                bbox_to_anchor=(0.5, -0.18), ncol=4)

plt.subplots_adjust(bottom=0.28, top=0.88, left=0.26, right=0.97)
plt.savefig("/home/user/parisima/assets/demo/parisima_vs_hosted.png",
            dpi=150, facecolor="white")
plt.close()
print("wrote assets/demo/parisima_vs_hosted.png")

# Square variant for LinkedIn
fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
fig.patch.set_facecolor("white")
for i, m in enumerate(models):
    vals = V[:, i]
    bars = ax.barh(y + offsets[i], vals, height=bar_h, color=COLORS[i], label=m,
                   edgecolor="white", linewidth=0.7, zorder=3)
    for j, b in enumerate(bars):
        ax.text(b.get_width() + 0.25, b.get_y() + b.get_height()/2,
                f"{int(b.get_width())}", va="center", ha="left",
                fontproperties=inter, fontsize=12,
                color="#222" if i != 0 else "#8B4513", fontweight="bold" if i == 0 else "normal")
ax.set_yticks(y)
ax.set_yticklabels(metrics, fontproperties=inter, fontsize=13)
ax.invert_yaxis()
ax.set_xlim(0, 23)
ax.set_xticks(range(0, 24, 2))
ax.set_xlabel("accounts correct (of 23)", fontproperties=inter, fontsize=12)
ax.set_title("PARISIMA 4B vs frontier hosted models\non 23 real Indian court judgments",
             fontproperties=inter, fontsize=16, pad=18, loc="left", weight="bold")
ax.text(0, -1.0, "18 Dec 2026 — same prompt, same scorer; PARISIMA runs locally on 4-thread CPU",
        fontproperties=inter, fontsize=11, color="#555", transform=ax.get_xaxis_transform())
ax.grid(True, axis="x", color="#eee", zorder=0)
ax.set_axisbelow(True)
for s in ("top","right"): ax.spines[s].set_visible(False)
for s in ("left","bottom"): ax.spines[s].set_color("#ccc")
ax.tick_params(colors="#555")
ax.legend(loc="upper center", frameon=False, fontsize=11, prop=inter,
          bbox_to_anchor=(0.5, -0.14), ncol=2)
plt.subplots_adjust(bottom=0.30, top=0.88, left=0.22, right=0.97)
plt.savefig("/home/user/parisima/assets/demo/parisima_vs_hosted_square.png",
            dpi=150, facecolor="white")
plt.close()
print("wrote assets/demo/parisima_vs_hosted_square.png")
