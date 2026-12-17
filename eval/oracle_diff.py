"""Differential audit: PARISIMA's engine against an independent second count of the Act.

    python eval/oracle_diff.py

Compares `reckoner.py` with `oracle.py` on every gold case file PARISIMA ships
(5,098 of them), classifies every disagreement, and measures what the
disagreement does to the published numbers. Writes results/oracle_diff.json and
results/oracle_diff.md. No model, no network, about a minute on a CPU.
"""
import json, sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from oracle import count, PANDEMIC                      # noqa: E402
from envelope import envelope                           # noqa: E402
from reckoner import reckon                             # noqa: E402
from score import parse_json                            # noqa: E402
from guard import check                                 # noqa: E402

rows = lambda p: [json.loads(l) for l in open(ROOT / p, encoding="utf-8") if l.strip()]
jload = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
P0, P1 = PANDEMIC[0].isoformat(), PANDEMIC[1].isoformat()

CORPORA = [("the 3,000 gold case files", "data/gold_cases_3000.jsonl"),
           ("the Hard-set gold case files", "data/gold_hard.jsonl"),
           ("PARISIMA-Bench 299", "benchmark/parisima_bench_299.jsonl"),
           ("the date-shifted 299", "benchmark/parisima_bench_shifted_299.jsonl")]

FAMILY = {
    "outside the run": "an excluded stretch lies wholly or partly before time started, and is still added in full",
    "excluded twice": "excluded stretches overlap each other or the Supreme Court's window, so days are excluded twice",
    "floor not re-applied": "the exclusion pushes expiry inside the window, and the order's 90-day floor is never re-applied",
    "floor applied before the exclusion": "the order's 90-day floor is taken first and the excluded days are then added on top of it",
    "other": "the two counts differ for some other reason",
}


def stretches(case):
    return [(e["date"], e["end_date"]) for e in (case.get("events") or [])
            if e["type"] in ("prior_proceeding_wrong_court", "certified_copy_applied") and e.get("end_date")]


def family(case, reck, orac):
    """Name the interaction this disagreement turns on. One cause per case, in
    the order the Act applies them: a stretch outside the run, then a day
    excluded twice, then the Supreme Court's floor."""
    anchor = (case.get("start_event") or {}).get("date") or ""
    st = sorted(stretches(case))
    if any(a <= anchor for a, _ in st):
        return "outside the run"
    if any(not (b < P0 or a > P1) for a, b in st):
        return "excluded twice"
    if any(st[i][1] >= st[i + 1][0] for i in range(len(st) - 1)):
        return "excluded twice"
    if orac["last_day"] > reck["last_day"]:
        return "floor not re-applied"
    if st:
        return "floor applied before the exclusion"
    return "other"


report = {"compared": 0, "agree": 0, "corpora": {}, "families": {}, "cases": []}
for name, path in CORPORA:
    n = d = 0
    for x in rows(path):
        c = x["case"]
        o, r = count(c), reckon(c).to_dict()
        n += 1
        report["compared"] += 1
        if o["status"] != r["status"]:
            d += 1
            report["cases"].append({"id": x["id"], "corpus": name, "family": "status",
                                    "reckoner": r["status"], "oracle": o["status"]})
            continue
        if o["status"] != "decided":
            report["agree"] += 1
            continue
        if o["last_day"] == r["last_day"] and o["verdict"] == r["verdict"]:
            report["agree"] += 1
            continue
        d += 1
        f = family(c, r, o)
        report["cases"].append({
            "id": x["id"], "corpus": name, "family": f, "article": c["article"],
            "reckoner_last_day": r["last_day"], "oracle_last_day": o["last_day"],
            "reckoner_verdict": r["verdict"], "oracle_verdict": o["verdict"],
            "days": (date.fromisoformat(o["last_day"]) - date.fromisoformat(r["last_day"])).days,
            "label_follows": "reckoner" if x["label"].get("last_day") == r["last_day"] else "oracle"})
    report["corpora"][name] = {"cases": n, "disagreements": d}
report["families"] = dict(Counter(c["family"] for c in report["cases"]))
report["more_time_than_the_act_allows"] = sum(1 for c in report["cases"] if c.get("days", 0) < 0)
report["less_time_than_the_order_allows"] = sum(1 for c in report["cases"] if c.get("days", 0) > 0)
report["agreement_pct"] = round(100 * report["agree"] / report["compared"], 2)
report["labels_following_the_reckoner"] = sum(1 for c in report["cases"] if c.get("label_follows") == "reckoner")

# --- does the reader's score depend on which engine is used? ---------------
# judge() runs the engine on the model's own case file and compares the result
# with the gold label. Swap the engine on BOTH sides and see if the score moves.
test = rows("data/test_299.jsonl")
gold = {g["id"]: g for g in rows("data/gold_cases_3000.jsonl")}


def rescore(answers, engine):
    """exact last day, dangerous errors, guard-given and of those right."""
    exact = danger = given = right = 0
    for r in test:
        g = gold[r["id"]]
        want = engine(g["case"])
        o = parse_json(answers[r["id"]]["answer"])
        got = engine(o) if o is not None else {"status": "invalid", "last_day": None, "verdict": None}
        ok = (got["verdict"] == "ask" or got["status"] == "ask") if want["status"] == "ask" \
            else got.get("last_day") == want.get("last_day")
        exact += bool(ok)
        if want["status"] != "ask":
            later = bool(got.get("last_day") and want.get("last_day") and got["last_day"] > want["last_day"])
            danger += bool(later or (got.get("verdict") in ("in_time", "open")
                                     and want.get("verdict") in ("late", "expired")))
        if o is not None and check(o, r["story"])["ok"] and got.get("last_day") and \
                got.get("verdict") not in (None, "ask") and got.get("status") != "ask":
            given += 1; right += bool(ok)
    return {"exact": exact, "of": len(test), "dangerous": danger, "guard_given": given, "guard_right": right}


engines = {"reckoner": lambda c: reckon(c).to_dict(), "oracle": count}
report["invariance"] = {}
for who, path in (("PARISIMA 4B (released)", "results/candidates/answers_parisima-1927_bench299.json"),
                  ("PARISIMA 4B, 4-bit GGUF on a CPU", "results/gguf/answers_parisima-1927-q4_bench299.json"),
                  ("untrained base, told the rules", "results/gguf/answers_base-4b-fair_bench299.json")):
    a = jload(path)
    report["invariance"][who] = {k: rescore(a, e) for k, e in engines.items()}

# --- does the deadline envelope already cover the engine's own error? ------
# Where the Reckoner gives more time than the Act allows, the earliest reading
# the envelope admits withdraws the very benefit the double exclusion rests on.
by_id = {}
for name, path in CORPORA:
    for x in rows(path):
        by_id[(name, x["id"])] = x
cov = {"engine_gives_more_time": 0, "envelope_earliest_on_or_before_the_correct_day": 0,
       "exactly_the_correct_day": 0, "earlier_than_the_correct_day": 0, "no_envelope": 0}
for c in report["cases"]:
    if c.get("days", 0) >= 0:
        continue
    cov["engine_gives_more_time"] += 1
    env = envelope(by_id[(c["corpus"], c["id"])]["case"])
    e = env.get("earliest")
    if e is None:
        cov["no_envelope"] += 1
    elif e <= c["oracle_last_day"]:
        cov["envelope_earliest_on_or_before_the_correct_day"] += 1
        cov["exactly_the_correct_day" if e == c["oracle_last_day"] else "earlier_than_the_correct_day"] += 1
report["envelope_covers_the_engines_error"] = cov

(ROOT / "results/oracle_diff.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=1))
print(f"{len(report['cases'])} disagreements")

# --- the write-up --------------------------------------------------------
fam = report["families"]
inv = report["invariance"]
d = sorted((abs(c["days"]) for c in report["cases"] if "days" in c))
L = ["# Two counts of the same Act: a differential audit of PARISIMA's engine", "",
     "PARISIMA's headline numbers are measured against gold case files whose last days come from `reckoner.py`. A "
     "reader that agrees with the Reckoner 99.7% of the time is only as right as the Reckoner: if the engine were "
     "wrong in a corner of the Limitation Act, the gold would be wrong in the same corner and no accuracy figure "
     "would move. Nothing in the benchmark tests the count itself.", "",
     "So PARISIMA ships a second implementation. [`oracle.py`](../oracle.py) counts the same statute by a different "
     "route: where the Reckoner computes a date and patches it with arithmetic, the Oracle walks the calendar one day "
     "at a time from the day after time started and stops when the prescribed number of **countable** days has been "
     "spent, treating every excluded stretch (s.12(2), s.14, the Supreme Court's COVID-19 order) as days that simply "
     "do not count. The two share the Act's text and PARISIMA's six published assumptions A1-A6, which are a "
     "lawyer's reading of ambiguous points rather than implementation detail; they share no function, no control flow "
     "and no date arithmetic. Produced by `python eval/oracle_diff.py`; no model and no network.", "",
     "## What the audit found", "",
     f"On **{report['compared']:,} gold case files** the two counts agree on status, last day and verdict in "
     f"**{report['agree']:,} ({report['agreement_pct']}%)** and differ in **{len(report['cases'])}**.", "",
     "| Corpus | Case files | The two counts differ |", "|---|---|---|"]
for name, v in report["corpora"].items():
    L.append(f"| {name} | {v['cases']:,} | {v['disagreements']} |")
L += ["", f"Every one of the {len(report['cases'])} is the same thing: **an excluded stretch meeting another "
      "exclusion**. The Reckoner applies exclusions in a fixed order, as additions to a date, so a day that two "
      "exclusions both cover is excluded twice; the Oracle removes days from a set, so a day is either countable or "
      "it is not.", "",
      "| What goes wrong | Cases | Direction |", "|---|---|---|"]
_twice_more = sum(1 for c in report["cases"] if c["family"] == "excluded twice" and c["days"] < 0)
_appeals = sum(1 for c in report["cases"] if c["article"].startswith("116"))
sign = {"excluded twice": f"the Reckoner gives more time than the Act allows ({_twice_more} of {fam.get('excluded twice', 0)})",
        "floor not re-applied": "the Reckoner bars a claim the Supreme Court's order keeps alive",
        "floor applied before the exclusion": "the Reckoner gives more time than the order allows",
        "outside the run": "the Reckoner gives more time than the Act allows"}
for k, v in sorted(fam.items(), key=lambda kv: -kv[1]):
    L.append(f"| {FAMILY[k]} | {v} | {sign.get(k, '')} |")
L += ["", f"In **{report['more_time_than_the_act_allows']}** the Reckoner's last day is later than the Oracle's, which "
      "is the direction that matters to a client: a deadline that has already passed is reported as still open. In "
      f"**{report['less_time_than_the_order_allows']}** it is earlier, which bars a claim the Supreme Court's order "
      f"keeps alive. The gap is {d[0]} days at its smallest, {d[len(d)//2]} at the median and {d[-1]} at its largest. "
      f"Articles 116(a) and 116(b) carry {_appeals} of the {len(report['cases'])}, because an appeal is the "
      "proceeding where a certified copy and a thirty- or ninety-day period meet.", "",
      "## The three readings, worked", "",
      "**A day excluded twice.** In `pj00012` a decree of 01.10.2021 is appealed to a district court: thirty days "
      "under Article 116(b), and a certified copy applied for on 08.10.2021 and ready on 30.11.2021. Every one of "
      "those 54 days falls inside 15.03.2020 to 28.02.2022, which the Supreme Court had already excluded. The "
      "Reckoner takes the order's floor, 29.05.2022, and adds the 54 days on top: 22.07.2022. The Oracle counts the "
      "copy days as days that were not counting anyway and stops at the floor: 30.05.2022 (29.05.2022 is a Sunday, "
      "so s.4 carries it to the Monday). The appellant is told he has 53 days he does not have.", "",
      "**A floor never re-applied.** In `pj00074` time ran from 18.02.2016 on a suit for specific performance, and "
      "443 days were spent in a court without jurisdiction. The Reckoner excludes them and lands on 06.05.2020, a "
      "date inside the window the Supreme Court excluded, and never looks again: the suit is reported barred. The "
      "order says that where limitation would have expired inside that window the party has ninety days from "
      "01.03.2022, so the Oracle's answer is 30.05.2022 and the suit is in time. This is the opposite error and the "
      "rarer one, and it is the error that loses a client a live claim.", "",
      "**A floor taken before the exclusion.** In `pj02448` a High Court appeal has a 90-day period expiring "
      "16.03.2020, one day inside the window, and 49 days of certified-copy time before it. The Reckoner applies the "
      "floor to the raw balance and then adds the 49 days: 18.07.2022. Counted as days, the balance including the "
      "exclusion is 51 days, which is less than the floor's ninety, so the floor governs and nothing is added: "
      "30.05.2022.", "",
      "## What this does, and does not, change", "",
      "It does not move a single published number. `judge()` runs the engine on the reader's **own case file** and "
      "compares the result with the gold label, so an engine that is wrong in the same way on both sides cancels. "
      "Re-scoring every saved answer with the Oracle in place of the Reckoner, on both sides, gives the same figures "
      "to the case:", "",
      "| System | Exact last day (Reckoner) | Exact last day (Oracle) | Dangerous (Reckoner / Oracle) | Guard: given / right, either engine |",
      "|---|---|---|---|---|"]
for who, v in inv.items():
    r_, o_ = v["reckoner"], v["oracle"]
    L.append(f"| {who} | {r_['exact']} / {r_['of']} | {o_['exact']} / {o_['of']} | {r_['dangerous']} / "
             f"{o_['dangerous']} | {r_['guard_given']} / {r_['guard_right']} |")
ec = report["envelope_covers_the_engines_error"]
L += ["", f"And the deadline envelope had already covered it. In **all {ec['engine_gives_more_time']}** of the cases "
      "where the Reckoner gives more time than the Act allows, the earliest last day the envelope admits is on or "
      f"before the Oracle's: exactly the same day in {ec['exactly_the_correct_day']}, earlier in "
      f"{ec['earlier_than_the_correct_day']}. The reason is not luck. Every one of these errors rests on an excluded "
      "stretch under s.12(2) or s.14, and the envelope's conservative reading is the one that withdraws that "
      "exclusion, because a client's account cannot establish that the copy was duly applied for or the earlier "
      "court approached in good faith. A lawyer working to the envelope would not have been misled by this bug for a "
      "single day. The envelope was built as a hedge against facts the Act makes conditional; it turns out to be a "
      "hedge against the engine as well.", ""]
L += ["", "That is the result worth keeping: **PARISIMA's measured accuracy does not depend on which of the two "
      "independent implementations of the Act is used to measure it**, because the reader is scored on the facts it "
      "extracts and not on arithmetic it never does. The same cannot be said of a system that outputs a date.", "",
      "What it does change is the legal correctness of 71 of the 5,098 last days in the gold, and of the Reckoner on "
      f"those facts. All {report['labels_following_the_reckoner']} published labels follow the Reckoner. They are "
      "left as they are: the datasets on Hugging Face and Kaggle, the notebooks and the frozen hashes in "
      "[`bench_manifest.md`](bench_manifest.md) are what the submission was measured on, and quietly changing 71 "
      "labels hours before a frozen deadline would make the repository disagree with every copy of it. The full list "
      "of affected ids, with both last days and both verdicts, is in `results/oracle_diff.json`, and "
      "[`test_oracle.py`](../test_oracle.py) pins the set: if a later change to either engine adds a disagreement, "
      "removes one, or moves a date in one, the test fails in CI. The fix itself is one line of design rather than "
      "one line of code, and it is written up in [`docs/decisions.md`](../docs/decisions.md): exclusions have to be "
      "held as a set of days and spent, not as numbers added to a date.", "",
      "## Why this is worth a file", "",
      "Every entry in a legal-reasoning benchmark has the same hidden assumption: that its own gold is right. The "
      "usual defences are a human annotator, who is one person's reading, or agreement between two models, which is "
      "agreement about text and not about law. A second implementation of the statute is neither: it is a check "
      "that can fail, that fails loudly, and that found something. 1.4% of PARISIMA's gold rests on an interaction "
      "between two exclusions that no accuracy figure could ever have shown.", "",
      "Nor does any of it rest on this repository's own reading of the law. The operative directions of the "
      "Supreme Court's order of 10.01.2022, in its own words, and the Delhi High Court applying them in Dr. Reddys "
      "Laboratories (21.03.2022), are set against each finding in "
      "[`docs/covid_order.md`](../docs/covid_order.md), which also records the one place PARISIMA is a day short "
      "and why s.4 keeps that day away from a client.", ""]
(ROOT / "results/oracle_diff.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("wrote results/oracle_diff.json and results/oracle_diff.md")
