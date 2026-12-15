"""Count the language of every account in the training sets and the test set, from the text itself.

The script decides the language from the letters: Latin is English; Telugu, Tamil, Kannada and Bengali have their own
scripts; Hindi and Marathi share Devanagari and are told apart by common words. On the 64 Hindi and Marathi accounts of
the test set, which carry a language tag, this agrees with the tag in 64 of 64.

  python tools/language_counts.py [folder with the two train_0.jsonl files]
Without a folder, the training sets are downloaded from Hugging Face.
"""
import json, sys, unicodedata, urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = {"LATIN": "en", "TELUGU": "te", "TAMIL": "ta", "KANNADA": "kn", "BENGALI": "bn"}
MARATHI = ["आहे", "होते", "आणि", "मला", "माझ्या", "केले", "नाही."]
HINDI = [" है", " था", "और", "मुझे", "मेरे", "किया", "नहीं"]
SETS = {"1,390": "adaption-indian-civil-case-extraction", "1,927": "adaption-indian-civil-dispute-extraction"}


def language(text):
    c = Counter(unicodedata.name(ch, "?").split()[0] for ch in text if ch.isalpha())
    script = c.most_common(1)[0][0]
    if script == "DEVANAGARI":
        return "mr" if sum(text.count(w) for w in MARATHI) > sum(text.count(w) for w in HINDI) else "hi"
    return SCRIPTS.get(script, script.lower())


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else None
    test = [json.loads(l) for l in open(ROOT / "benchmark/parisima_bench_299.jsonl", encoding="utf-8")]
    tagged = [r for r in test if r["lang"] in ("hi", "mr")]
    agree = sum(language(r["story"]) == r["lang"] for r in tagged)
    print(f"check on tagged Hindi/Marathi test accounts: {agree} of {len(tagged)} agree")
    print("test 299:", dict(Counter(language(r["story"]) for r in test).most_common()))
    for label, name in SETS.items():
        if folder:
            lines = (Path(folder) / f"{name}.jsonl").read_text(encoding="utf-8").splitlines()
        else:
            url = f"https://huggingface.co/datasets/Srija9632/{name}/resolve/main/data/train_0.jsonl"
            lines = urllib.request.urlopen(url).read().decode("utf-8").splitlines()
        rows = [json.loads(l) for l in lines if l.strip()]
        langs = Counter(language(r["prompt"].split("Client's account:\n")[-1]) for r in rows)
        print(f"{label} rows ({len(rows)}):", dict(langs.most_common()))


if __name__ == "__main__":
    main()
