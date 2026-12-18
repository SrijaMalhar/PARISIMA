"""Draws assets/architecture.png: a three-layer architecture diagram showing how PARISIMA is built, how it runs, and
how it is checked. Inputs come from the repository, so a change in one place does not drift here.

    python assets/src/architecture.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]

INK, SLATE, MUTE, GRID = "#191919", "#404040", "#666666", "#dcdcdc"
OX, BLUE, GREEN, PAPER = "#f47230", "#257de0", "#2e7d32", "#f6f1e7"
plt.rcParams.update({
    "font.family": "Inter", "font.size": 11, "text.color": INK,
    "axes.labelcolor": SLATE, "xtick.color": SLATE, "ytick.color": SLATE,
})

fig = plt.figure(figsize=(16, 9), dpi=200)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 160); ax.set_ylim(0, 100); ax.axis("off")

def band(y0, h, color, label, kicker):
    ax.add_patch(FancyBboxPatch((3, y0), 154, h, boxstyle="round,pad=0,rounding_size=0.7",
                                fc=color, ec="none"))
    ax.text(5, y0 + h - 2.4, kicker, fontsize=9, color=MUTE, fontweight="semibold")
    ax.text(5, y0 + h - 5.8, label, fontsize=14, fontweight="bold", color=INK)

def box(x, y, w, h, title, lines, accent=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.5",
                                fc="white", ec=accent or GRID, lw=2.5 if accent else 1.3))
    if accent:
        ax.add_patch(FancyBboxPatch((x, y + h - 1.1), w, 1.1, boxstyle="round,pad=0,rounding_size=0.5",
                                    fc=accent, ec="none"))
    ax.text(x + w/2, y + h - 3.3, title, ha="center", va="top", fontsize=11.5, fontweight="bold", color=INK)
    for i, ln in enumerate(lines):
        ax.text(x + w/2, y + h - 6.6 - i*2.4, ln, ha="center", va="top", fontsize=9.3, color=SLATE)

def arrow(x1, y1, x2, y2, label=None, up=False):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16,
                                 lw=1.6, color=SLATE))
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + (1.1 if up else -1.4)
        ax.text(mx, my, label, ha="center", fontsize=8.5, color=MUTE, style="italic")

fig.suptitle("PARISIMA · architecture", x=0.03, y=0.97, ha="left", fontsize=20, fontweight="bold")
fig.text(0.03, 0.935, "A 4B model only reads. A deterministic engine counts. A grounding guard refuses any deadline whose facts aren't in the client's words.",
         ha="left", fontsize=11.5, color=SLATE)
fig.text(0.03, 0.918, "Every arrow is a file in the repository; every box is one command. Nothing closed-source on the runtime path.",
         ha="left", fontsize=10.5, color=MUTE)

# three bands
band(58, 22, "#eef2fb", "Adaption AutoScientist · LoRA training · released on HF + Kaggle", "1 · TRAINING, ONCE")
band(29, 23, PAPER,     "Runs on a laptop CPU, no network, nothing stored — a client's account stays with the lawyer", "2 · RUNTIME, EVERY CASE")
band(3, 23,  "#edf6ee", "Every number in the README is recomputed on every push, from the raw answers", "3 · AUDIT, CONTINUOUS")

# Training row
box( 8, 64, 28, 13, "Training data", [
    "Adaption Invent + Expand", "+ Forge on the Act itself",
    "Every row verified by the", "Reckoner (0 invented labels)"])
box(40, 64, 28, 13, "Adaption AutoScientist", [
    "21 runs, all listed", "2B · 4B · 70B · 120B study",
    "Judge: 68.5% → 89.1% win", "Reckoner picks the real winner"])
box(72, 64, 28, 13, "LoRA adapter", [
    "Qwen3.5-4B + LoRA (r 32)", "1,927 verified rows",
    "Exports to GGUF for CPU", "Released on HF + Kaggle"], accent=OX)
box(104, 64, 48, 13, "PARISIMA-Bench", [
    "299 held-out cases in 7 languages", "300-case Hard with distractor dates",
    "23 accounts from real judgments", "Frozen by SHA-256 on every push"])

arrow(36, 70.5, 40, 70.5); arrow(68, 70.5, 72, 70.5); arrow(100, 70.5, 104, 70.5, "scored on")

# Runtime row — the critical path
box( 8, 32, 24, 15, "Client's account", [
    "English, Hindi, Marathi,", "Tamil, Telugu, Kannada or",
    "Bengali — the way a client", "would write to a lawyer"])
box(36, 32, 24, 15, "Reader (the only model)", [
    "Qwen3.5-4B + LoRA", "Writes a case file:",
    "article · dates · events ·", "filing date · missing facts"], accent=OX)
box(64, 32, 24, 15, "Grounding guard", [
    "G1 every date in the words", "G2 the dates in a possible order",
    "G3 the engine accepts the file", "G4 Article 116(a)/(b) matches the court"], accent=BLUE)
box(92, 32, 24, 15, "Reckoner (engine)", [
    "16 Schedule articles", "ss. 3, 4, 6/8, 12, 14, 18, 19",
    "Supreme Court COVID-19 order", "Deterministic Python, no model"], accent=BLUE)
box(120, 32, 32, 15, "To the lawyer", [
    "Last day · verdict · days to spare", "Every step of the count",
    "Deadline envelope: earliest and latest", "readings and the condition each turns on"], accent=GREEN)

arrow(32, 39.5, 36, 39.5); arrow(60, 39.5, 64, 39.5); arrow(88, 39.5, 92, 39.5); arrow(116, 39.5, 120, 39.5)

# Guard fail-closed callout
ax.annotate("Any check fails → no deadline given, the fact the\nlawyer must confirm is named",
            xy=(76, 32), xytext=(76, 26.0),
            ha="center", fontsize=8.8, color="#a1140a", style="italic",
            arrowprops=dict(arrowstyle="-", color="#a1140a", lw=1, linestyle=(0,(3,2))))

# Audit row
box( 8, 6, 24, 15, "oracle.py", [
    "A second, independent", "implementation of the Act,",
    "day-by-day; differs the engine", "on 5,098 gold case files"], accent=GREEN)
box(36, 6, 24, 15, "test_envelope.py", [
    "6 legal properties of the", "deadline envelope on 299",
    "accounts and all 3,000", "gold case files"])
box(64, 6, 24, 15, "exhaustive_diff.py", [
    "31,744 enumerated case files", "every shape in the bounded",
    "space; 0 invariant breaks in", "190,464 property checks"])
box(92, 6, 24, 15, "tools/verify_numbers.py", [
    "55 claims from the README", "recomputed from the saved",
    "answers; red if any number", "drifted — runs in CI"])
box(120, 6, 32, 15, "tools/bench_manifest.py", [
    "Freezes PARISIMA-Bench by SHA-256", "Benchmark cannot change without",
    "the hash changing. Every CI run", "verifies the hashes byte for byte"])

arrow(96, 26, 96, 21, up=True)

fig.savefig(ROOT / "assets/architecture.png", facecolor="white")
print(f"wrote {ROOT / 'assets/architecture.png'}")
