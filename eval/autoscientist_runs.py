"""Writes results/autoscientist_runs.md from the Adaption API, so the run list cannot drift from the truth.

  ADAPTION_API_KEY=... python eval/autoscientist_runs.py
Every AutoScientist experiment on the account is listed with its base model, dataset, chosen hyperparameters and
judged win rate. The win rate is Adaption's own judge comparing the trained model with the base on the dataset's
held-out rows: a preference, not legal accuracy. Which reader is released is decided by the exact last day on
PARISIMA-Bench (results/headtohead_summary.md) and on the real-judgment accounts (results/real_judgments.md).
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# What each run was for, and where its measured result lives. Runs not named here are listed as experiments.
NOTES = {
    "18f71f8a": "**Released first**: the 1,390-row reader. 94.3% exact last day on PARISIMA-Bench.",
    "743ff8f8": "**Released, recommended**: the 1,927-row reader. 99.7% exact last day on PARISIMA-Bench.",
    "164eb88e": "**The Adaptive Data ablation**: the same 1,390 cases trained on Adaption's rewritten answers (`fused_generation`) instead of the engine-verified ones. Judged 89.1%, the highest of any PARISIMA run, and 50.2% exact last day against 94.3% for the verified rows of the same cases.",
    "78e5f383": "The 1,927-row twin of the ablation, also trained on the rewrites. Judged 89.0%, never scored on the benchmark, not released.",
    "a36cb489": "The verified 1,927 rows again at a smaller rank, as a check on the recipe. Not released.",
    "106d50d5": "5,000 Adaption Invent rows. Quality beat quantity: about 1,400 verified rows did better.",
    "8abf5e76": "2,000 Invent rows, the first attempt. 1.9% judged win rate.",
    "6e8a386b": "10-language reader on the verified rows plus their translations (Adaption Expand). Judged 25 before training to 75 after, on that dataset's own held-out rows. Translations changed the words, not the facts, and this reader was not released.",
    "a8879d9d": "Size study: the same verified rows on Qwen3.5-2B. The 2B export is on the `qwen3.5-2b` branch of the model repo.",
    "4934ac9a": "Size study: Gemma-3-4B. A 100% judged win rate on that dataset's held-out rows, which is exactly why a judged win rate is not released as accuracy.",
    "f624a128": "Size study: Qwen3-4B-Base, the previous generation of the same size.",
    "e5dcc7b8": "Size study: a 120B model. Scoring it on the benchmark needs hardware beyond the free tier, so it is reported as trained, not as a result.",
    "515f0934": "Candidate: 1,927 verified rows plus 993 hard ones. Rejected on the measured result (results/candidates.md).",
    "cd819865": "Candidate: Reckoner-gated Adaptive Data rewrites. Rejected on the measured result.",
    "342d7cef": "The same candidate retrained with the released reader's recipe. 95.0% exact last day, still behind 99.7%. Not released.",
    "22138d0f": "The gated-rewrites candidate retrained with the released recipe. 90.0% exact last day. Not released.",
    "efebd2fa": "Size study: Qwen3.5-9B on the same 1,927 verified rows as the released 4B reader. 85.16% judged (above the released 4B's 65.9%, below the Adaptive Data ablation's 89.1%). Released as a size-study adapter; not scored on the 299-case benchmark before submission.",
    "3263192a": "Size study: Mixtral 8x7B Instruct (MoE, 46.7B total / 12.9B active) on the same 1,927 verified rows. 73.35% judged — below the dense 9B run at 85.16% and the dense 2B run at 86.5%. On this task the MoE architecture with 12.9B active parameters does not beat a dense 9B model trained on the same data.",
}


def main():
    from adaption import Adaption
    c = Adaption(api_key=os.environ.get("ADAPTION_API_KEY", "set-by-the-proxy"))
    datasets = {d.dataset_id: (d.name, d.row_count) for d in c.datasets.list()}
    runs = sorted(c.autoscientist.list(), key=lambda x: x.created_at)
    L = ["# Every AutoScientist run", "",
         f"All {len(runs)} training runs on the account, written from the Adaption API by `eval/autoscientist_runs.py`, so this list "
         "cannot drift from what was actually run. The win rate is Adaption's own judge (Gemini 3.1 Pro) comparing the trained "
         "model with the base model on the dataset's held-out rows, with ties counted as half: it is a preference, not legal "
         "accuracy. Which reader is released is decided by the exact last day on PARISIMA-Bench "
         "([`results/headtohead_summary.md`](headtohead_summary.md)) and on the real-judgment accounts "
         "([`results/real_judgments.md`](real_judgments.md)).", "",
         "| Run | Date | Base model | Training data | Rows | Answers trained on | LoRA r | Epochs | LR | Judged win rate | What it was for |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for e in runs:
        h = e.best_hyperparams
        g = lambda k: getattr(h, k, None) if h is not None else None
        name, rows = datasets.get(e.dataset_id, ("(dataset removed)", ""))
        wr = f"{100 * e.best_win_rate:.1f}%" if e.best_win_rate is not None else "-"
        note = NOTES.get(e.id[:8], "Experiment; not released.")
        col = getattr(e.column_mapping, "completion", None) or "-"
        col = "Adaptive Data rewrites" if col == "fused_generation" else ("as uploaded" if col == "original_completion" else col)
        head = f"| `{e.id[:8]}` | {e.created_at:%d %b} | {e.model} | `{name}` | {rows} | {col} | "
        L.append(head + (f"{g('lora_r'):.0f} | {g('n_epochs') or 0:.0f} | {g('learning_rate') or 0:g} | {wr} | {note} |"
                         if g('lora_r') else f"- | - | - | {wr} | {note} |"))
    L += ["", "Every run finished. The two readers in the released stack are `18f71f8a` (1,390 rows) and `743ff8f8` "
          "(1,927 rows, recommended); nothing else here is released, and each row says why."]
    (ROOT / "results/autoscientist_runs.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:8]))


if __name__ == "__main__":
    main()
