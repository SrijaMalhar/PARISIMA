"""Freeze PARISIMA-Bench: SHA-256, size and row count of every test file, so anyone can check that the files
behind the published numbers are the files they downloaded.

    python tools/bench_manifest.py          # write results/bench_manifest.json and .md
    python tools/bench_manifest.py --check  # exit 1 if any file differs from the manifest (run in CI)
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [
    ("data/test_ids_299.json", "the 299 held-out case ids"),
    ("data/test_299.jsonl", "the 299 held-out accounts with gold case files"),
    ("data/test_shifted.jsonl", "the date-shifted metamorphic split"),
    ("data/gold_hard.jsonl", "Hard-set gold case files"),
    ("data/real_cases_v1.json", "26 real judgments, the court's facts and verdicts"),
    ("data/real_accounts.jsonl", "23 client accounts written from real judgments"),
    ("data/out_of_scope_30.jsonl", "30 disputes beyond the 16 articles"),
    ("data/gold_cases_3000.jsonl", "all 3,000 gold case files (test ids are a subset)"),
    ("release/bench/parisima_bench_299.jsonl", "PARISIMA-Bench as released on Hugging Face and Kaggle"),
    ("release/bench/parisima_bench_shifted_299.jsonl", "released date-shifted split"),
    ("release/bench/parisima_real_cases_26.json", "released real judgments"),
    ("release/bench/real_accounts.jsonl", "released real-judgment accounts"),
    ("release/bench/hosted_model_answers.jsonl", "every hosted-model answer behind the baseline table"),
]
JSON_OUT = os.path.join(ROOT, "results", "bench_manifest.json")
MD_OUT = os.path.join(ROOT, "results", "bench_manifest.md")


def describe(rel):
    path = os.path.join(ROOT, rel)
    data = open(path, "rb").read()
    if rel.endswith(".jsonl"):
        rows = sum(1 for line in data.splitlines() if line.strip())
    else:
        obj = json.loads(data)
        rows = len(obj) if isinstance(obj, (list, dict)) else 1
    return {"file": rel, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "rows": rows}


def main():
    current = [dict(describe(f), what=w) for f, w in FILES]
    if "--check" in sys.argv:
        frozen = {e["file"]: e for e in json.load(open(JSON_OUT))["files"]}
        bad = [e["file"] for e in current if frozen.get(e["file"], {}).get("sha256") != e["sha256"]]
        for f in bad:
            print("CHANGED:", f)
        print(f"{len(current) - len(bad)} of {len(current)} benchmark files match results/bench_manifest.json")
        sys.exit(1 if bad else 0)
    json.dump({"note": "SHA-256 of every PARISIMA-Bench file. Check with: python tools/bench_manifest.py --check",
               "files": current}, open(JSON_OUT, "w"), indent=1)
    with open(MD_OUT, "w") as f:
        f.write("# PARISIMA-Bench, frozen\n\n"
                "SHA-256 of every file behind the published numbers. `python tools/bench_manifest.py --check` recomputes "
                "them and fails if any file has changed; CI runs it on every push, so a test file cannot change "
                "without the check failing in public. To check a download from Hugging Face or Kaggle, run "
                "`sha256sum` on it and compare with the table.\n\n"
                "| File | What it is | Rows | SHA-256 |\n|---|---|---|---|\n")
        for e in current:
            f.write(f"| `{e['file']}` | {e['what']} | {e['rows']:,} | `{e['sha256']}` |\n")
    print(f"wrote {len(current)} files to results/bench_manifest.json and .md")


if __name__ == "__main__":
    main()
