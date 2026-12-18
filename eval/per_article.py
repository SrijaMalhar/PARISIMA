"""Per-article accuracy on PARISIMA-Bench 299 and on the real-judgment accounts, for the released reader.

A single average can hide a weak article. This script counts, article by article, how often the reader got the exact
last day and how often it chose the article the gold had, then writes a table a reader can sort by.

    python eval/per_article.py          writes results/per_article.json and results/per_article.md
"""
import json, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from analyze import judge                # noqa: E402
from score import parse_json             # noqa: E402

load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
jload = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))

# One-line description of each of the 16 articles the engine covers
ART_DESC = {
    "14": "Compensation for wrongful act",
    "15": "Compensation for a ship's loss",
    "18": "Enforce a mortgage by sale",
    "19": "Money lent, no repayment date",
    "21": "Money lent on a demand",
    "22": "Money lent on the condition of a writing",
    "52": "Price of goods sold on credit",
    "54": "Specific performance of a contract",
    "55": "Breach of contract, undated",
    "59": "Cancel or set aside an instrument",
    "65": "Possession based on title",
    "113": "Other suits (residuary)",
    "116(a)": "Appeal, trial court → District Court",
    "116(b)": "Appeal, trial court → High Court",
    "123": "Set aside an ex-parte decree",
    "137": "Any other application (residuary)",
}


def table(name, rows, answers):
    buckets = defaultdict(lambda: {"n": 0, "exact": 0, "article_right": 0})
    for r in rows:
        a = answers.get(r["id"], {}).get("answer", "")
        j = judge("reader", a, r)
        o = parse_json(a) if a else None
        read_art = str((o or {}).get("article") or "").lower().replace("article", "").strip()
        b = buckets[r["case"]["article"]]
        b["n"] += 1
        b["exact"] += j["last_day_ok"]
        b["article_right"] += int(read_art == r["case"]["article"].lower())
    out = []
    for art in sorted(buckets, key=lambda a: -buckets[a]["n"]):
        b = buckets[art]
        out.append({"article": art, "description": ART_DESC.get(art, ""),
                    "n": b["n"], "exact": b["exact"], "article_right": b["article_right"]})
    return {"set": name, "rows": out, "total": sum(b["n"] for b in buckets.values()),
            "exact_total": sum(b["exact"] for b in buckets.values()),
            "article_right_total": sum(b["article_right"] for b in buckets.values())}


def main():
    bench = load(ROOT / "data/test_299.jsonl")
    real = load(ROOT / "data/real_accounts.jsonl")
    hard_all = {r["id"]: r for r in load(ROOT / "data/gold_hard.jsonl")}
    ha = jload(ROOT / "results/candidates/answers_parisima-1927_hard300.json")
    hard = [hard_all[i] for i in ha if i in hard_all]
    bench_t = table("PARISIMA-Bench, 299 accounts, 7 languages", bench,
                    jload(ROOT / "results/candidates/answers_parisima-1927_bench299.json"))
    hard_t = table("PARISIMA-Bench Hard, 300 accounts with distractor dates", hard, ha)
    real_t = table("23 accounts from real judgments", real,
                   jload(ROOT / "results/candidates/answers_parisima-1927_real.json"))
    doc = {"reader": "PARISIMA 4B, verified 1,927 rows (released)", "sets": [bench_t, hard_t, real_t]}
    (ROOT / "results/per_article.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")

    L = ["# The released reader, article by article", "",
         "A single average can hide a weak article. This table counts, article by article, how often the released",
         "reader got the exact last day and how often it chose the article the gold had. Produced by",
         "`python eval/per_article.py` from the saved answers; no model and no network.", ""]
    for s in doc["sets"]:
        L += [f"## {s['set']}", "",
              f"**Exact last day: {s['exact_total']} of {s['total']}.** **Right article: {s['article_right_total']} of {s['total']}.**", "",
              "| Article | What it is | Accounts | Exact last day | Right article |",
              "|---|---|---|---|---|"]
        for r in s["rows"]:
            pct_e = r["exact"] / r["n"] * 100
            pct_a = r["article_right"] / r["n"] * 100
            L.append(f"| **{r['article']}** | {r['description']} | {r['n']} | {r['exact']}/{r['n']} ({pct_e:.0f}%) | {r['article_right']}/{r['n']} ({pct_a:.0f}%) |")
        L.append("")
    (ROOT / "results/per_article.md").write_text("\n".join(L), encoding="utf-8")
    print("wrote results/per_article.json and results/per_article.md")
    for s in doc["sets"]:
        print(f"  {s['total']:4d}  exact {s['exact_total']}  article {s['article_right_total']}  {s['set']}")


if __name__ == "__main__":
    main()
