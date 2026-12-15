"""Audit Adaptive Data's rewrites against the Reckoner, row by row, on both published training sets.

Each published row keeps the engine-verified completion and Adaptive Data's "enhanced_completion" side by side.
Because the Reckoner knows the right answer for every row, a rewrite can be checked exactly: did it keep the legal
article, and does its case file still give the same status, verdict and last day?

  python tools/adaptive_data_audit.py [folder with the two train_0.jsonl files]
Without a folder, the two datasets are downloaded from Hugging Face. Writes results/adaptive_data_audit.json.
"""
import json, sys, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from reckoner import reckon
from score import parse_json

SETS = {"1,390": "adaption-indian-civil-case-extraction", "1,927": "adaption-indian-civil-dispute-extraction"}


def outcome(case):
    try:
        r = reckon(case).to_dict()
        return r["status"], r.get("verdict"), r.get("last_day")
    except Exception:
        return "invalid", None, None


def art(c):
    return str((c or {}).get("article") or "").replace(" ", "").lower()


def load(name, folder):
    if folder:
        return (Path(folder) / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
    url = f"https://huggingface.co/datasets/Srija9632/{name}/resolve/main/data/train_0.jsonl"
    return urllib.request.urlopen(url).read().decode("utf-8").splitlines()


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else None
    out = {}
    for label, name in SETS.items():
        rows = [json.loads(l) for l in load(name, folder) if l.strip()]
        c = Counter(); per_art = defaultdict(Counter); changes = Counter()
        for r in rows:
            o = parse_json(r["completion"]); e = parse_json(r.get("enhanced_completion") or "")
            a = art(o)
            per_art[a]["rows"] += 1
            if e is None or not art(e):
                c["article_lost"] += 1; per_art[a]["article_changed"] += 1
            elif art(e) != a:
                c["article_changed"] += 1; per_art[a]["article_changed"] += 1
                changes[f"{o['article']} -> {e.get('article')}"] += 1
            if e is None or outcome(e) != outcome(o):
                c["outcome_changed"] += 1; per_art[a]["outcome_changed"] += 1
        n = len(rows)
        out[label] = {"rows": n, "prompts_rewritten": sum(1 for r in rows if (r.get("enhanced_prompt") or r["prompt"]) != r["prompt"]),
                      "article_changed_or_lost": c["article_changed"] + c["article_lost"],
                      "article_changed": c["article_changed"], "article_lost": c["article_lost"],
                      "legal_outcome_changed": c["outcome_changed"], "legal_outcome_kept": n - c["outcome_changed"],
                      "top_article_changes": dict(changes.most_common(10)),
                      "by_article": {k: dict(v) for k, v in sorted(per_art.items())}}
        print(f"{label} rows: article changed or lost {out[label]['article_changed_or_lost']} "
              f"({100 * out[label]['article_changed_or_lost'] / n:.1f}%), legal outcome changed {c['outcome_changed']} "
              f"({100 * c['outcome_changed'] / n:.1f}%)")
    (ROOT / "results/adaptive_data_audit.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
