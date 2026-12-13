"""Split the verified HARD accounts into a training part and a held-out test (PARISIMA-Bench Hard), and write the
training files for the second-generation reader.

  data/hard_test_300.jsonl   held-out test in the bench format (id, lang, story, case, label); never trained on
  data/hard_train.jsonl      prompt/completion rows (prompt = the exact reader prompt + account; completion = gold case file)
  data/pref_pairs_train.jsonl  verified preference pairs built only from the training part (tools/make_pref_pairs.py)

The split is fixed by a hash of the case id, so it does not depend on the order rows were written in.
Usage: python tools/build_train_v2.py data/hard_verified.jsonl
"""
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prompts import READER_INSTRUCTIONS  # noqa: E402

N_TEST = 300


def key(i):
    return hashlib.sha256(("parisima-hard-split:" + i).encode()).hexdigest()


def main():
    rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
    rows.sort(key=lambda r: key(r["id"]))
    test, train = rows[:N_TEST], rows[N_TEST:]
    with open(ROOT / "data/hard_test_300.jsonl", "w", encoding="utf-8") as f:
        for r in sorted(test, key=lambda r: r["id"]):
            f.write(json.dumps({k: r[k] for k in ("id", "lang", "story", "case", "label", "distractors")}, ensure_ascii=False) + "\n")
    with open(ROOT / "data/hard_train.jsonl", "w", encoding="utf-8") as f:
        for r in sorted(train, key=lambda r: r["id"]):
            f.write(json.dumps({"id": r["id"], "prompt": READER_INSTRUCTIONS + "\n\nClient's account:\n" + r["story"],
                                "completion": json.dumps(r["case"], ensure_ascii=False, separators=(",", ":"))},
                               ensure_ascii=False) + "\n")
    tmp = ROOT / "data/_hard_train_full.jsonl"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in train:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    subprocess.run([sys.executable, str(ROOT / "tools/make_pref_pairs.py"), str(tmp), "--out",
                    str(ROOT / "data/pref_pairs_train.jsonl")], check=True)
    tmp.unlink()
    print("test", len(test), dict(Counter(r["lang"] for r in test)), dict(Counter(r["label"]["status"] for r in test)))
    print("train", len(train))


if __name__ == "__main__":
    main()
