"""The fair baseline prompt: the untrained base model, given everything the trained reader learned from its data.

The headline comparison (base 0.0% against the trained reader's 99.7%) uses the same prompt for both, which is the
prompt the reader was trained on. That is the right comparison for "did training help", but it is a weak baseline
for "is a 4B model simply unable to do this": an untrained model has never seen the output shape. This builds a
fairer prompt for the base model: the same instructions, plus the full list of articles with their periods and
triggers, the sections that matter, and three worked examples taken from the training pool and never from the 299
test cases. If the base model can do the task at all when told the rules, this prompt is where it shows.

  python eval/fair_base_prompt.py <the reader's training jsonl>      # prints the prompt
"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prompts import READER_INSTRUCTIONS
from reckoner import ARTICLES

# Three English rows of the released reader's own training set, picked for three different articles.
TRAIN = "https://huggingface.co/datasets/Srija9632/adaption-indian-civil-dispute-extraction/resolve/main/train.jsonl"
EXAMPLE_ARTICLES = ["19", "116(a)", "113"]


def article_table():
    unit = {"y": "years", "d": "days"}
    L = ["Articles this task uses, with the period and the event that starts it:"]
    for art, (u, n, triggers, proc) in ARTICLES.items():
        L.append(f"- Article {art}: {proc}, {n} {unit[u]}, from {' or '.join(sorted(triggers))}")
    return "\n".join(L)


def build(train_path=None):
    """train_path: a jsonl of the reader's training rows (prompt, completion). Examples are checked against the test set."""
    rows = [json.loads(l) for l in open(train_path, encoding="utf-8") if l.strip()]
    stories = {json.loads(l)["story"] for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8")}
    examples, used = [], set()
    for art in EXAMPLE_ARTICLES:
        for r in rows:
            account = r["prompt"].split("Client's account:\n")[-1].strip()
            c = json.loads(r["completion"])
            if c.get("article") != art or art in used or account in stories or not account.isascii():
                continue
            used.add(art)
            examples.append("Client's account:\n" + account + "\n\nCase file:\n" + json.dumps(c, ensure_ascii=False))
            break
    assert len(examples) == len(EXAMPLE_ARTICLES), used
    return (READER_INSTRUCTIONS + "\n\n" + article_table()
            + "\n\nSections that change the count: s.4 (if the last day is a holiday, the next working day), s.12 (for an "
              "appeal, the days spent getting the certified copy are excluded), s.14 (time spent in a court without "
              "jurisdiction is excluded), s.18 (a signed written acknowledgment before time runs out restarts the period), "
              "s.19 (a part payment with a written record restarts it, for money claims), and the Supreme Court's order "
              "excluding 15.03.2020 to 28.02.2022. You do not apply them: you only record the events so the engine can.\n\n"
              "Three worked examples:\n\n" + "\n\n".join(examples) + "\n\nNow do the same for this account.")


if __name__ == "__main__":
    print(build(sys.argv[1]))
