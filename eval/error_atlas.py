"""Every error the released reader makes, classified: an atlas of the failures, not just a count.

A score says how often a reader is right. It does not say what goes wrong when it is wrong, and for a legal tool that
is the part a lawyer needs: a reader that misreads a date is a different risk from one that picks the wrong article,
and both are different from one that reads everything correctly and is failed by the engine.

This reads the released reader's saved answers for all three test sets, compares the case file it wrote with the gold
case file field by field, and names the first thing that differs. No model and no network.

    python eval/error_atlas.py          writes results/error_atlas.json and results/error_atlas.md
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from analyze import judge          # noqa: E402
from score import parse_json       # noqa: E402
from guard import check            # noqa: E402

load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
jload = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))

# The first difference that is found, in this order, is the cause reported for that case.
ORDER = [
    ("unreadable", "the answer was not a case file at all"),
    ("wrong article", "the Schedule article, which fixes the period and what starts it"),
    ("wrong proceeding", "suit, appeal or application"),
    ("wrong start event", "what starts the clock"),
    ("wrong start date", "the date the clock starts from"),
    ("wrong filing date", "the date the case was filed"),
    ("wrong as-of date", "the date the client is asking on"),
    ("event invented", "an event in the case file that the gold does not have"),
    ("event missed", "an event the gold has that the case file does not"),
    ("event wrong", "an event of the right count but the wrong type, date or span"),
    ("asked instead of answering", "held back for a missing fact where the gold decides"),
    ("answered instead of asking", "gave a date where the gold asks for a missing fact"),
    ("engine disagreed", "the case file matches the gold exactly, so the difference is not the reader's"),
]


def ev_key(e):
    return (str(e.get("type") or ""), str(e.get("date") or ""), str(e.get("end_date") or ""))


def cause(o, gc, gl, verdict):
    if o is None:
        return "unreadable"
    g_ev = sorted(ev_key(e) for e in (gc.get("events") or []))
    o_ev = sorted(ev_key(e) for e in (o.get("events") or []))
    if str(o.get("article") or "").lower().replace("article", "").strip() != gc["article"].lower():
        return "wrong article"
    if (o.get("proceeding") or "") != gc.get("proceeding"):
        return "wrong proceeding"
    gs, os_ = gc.get("start_event") or {}, o.get("start_event") or {}
    if (os_.get("type") or "") != (gs.get("type") or ""):
        return "wrong start event"
    if (os_.get("date") or "") != (gs.get("date") or ""):
        return "wrong start date"
    if (o.get("filing_date") or "") != (gc.get("filing_date") or ""):
        return "wrong filing date"
    if (o.get("as_of_date") or "") != (gc.get("as_of_date") or ""):
        return "wrong as-of date"
    if len(o_ev) > len(g_ev):
        return "event invented"
    if len(o_ev) < len(g_ev):
        return "event missed"
    if o_ev != g_ev:
        return "event wrong"
    if gl["status"] != "ask" and verdict == "ask":
        return "asked instead of answering"
    if gl["status"] == "ask" and verdict != "ask":
        return "answered instead of asking"
    return "engine disagreed"


def atlas(name, rows, answers, has_story):
    out = {"set": name, "n": len(rows), "errors": [], "by_cause": {}, "guard": None}
    held = held_wrong = 0
    for r in rows:
        a = answers.get(r["id"], {}).get("answer", "")
        j = judge("reader", a, r)
        o = parse_json(a) if a else None
        passed = has_story and o is not None and check(o, r["story"])["ok"]
        if has_story and not passed:
            held += 1
            held_wrong += not j["last_day_ok"]
        if j["last_day_ok"]:
            continue
        c = cause(o, r["case"], r["label"], j["verdict"])
        out["errors"].append({
            "id": r["id"], "lang": r.get("lang"), "cause": c,
            "gold_article": r["case"]["article"],
            "read_article": (o or {}).get("article"),
            "gold_last_day": r["label"]["last_day"], "read_last_day": j["last_day"],
            "dangerous": bool(j.get("dangerous")),
            "reached_the_lawyer": (passed if has_story else None),
        })
        out["by_cause"][c] = out["by_cause"].get(c, 0) + 1
    if has_story:
        out["guard"] = {"held_back": held, "of_those_wrong": held_wrong,
                        "errors_that_reached_the_lawyer": sum(e["reached_the_lawyer"] for e in out["errors"])}
    out["errors_total"] = len(out["errors"])
    out["dangerous_total"] = sum(e["dangerous"] for e in out["errors"])
    return out


def main():
    sets = []
    bench = load(ROOT / "data/test_299.jsonl")
    sets.append(atlas("PARISIMA-Bench, 299 accounts, 7 languages", bench,
                      jload(ROOT / "results/candidates/answers_parisima-1927_bench299.json"), True))

    hard_all = {r["id"]: r for r in load(ROOT / "data/gold_hard.jsonl")}
    ha = jload(ROOT / "results/candidates/answers_parisima-1927_hard300.json")
    hard = [hard_all[i] for i in ha if i in hard_all]
    sets.append(atlas("PARISIMA-Bench Hard, 300 accounts with distractor dates", hard, ha, False))

    real = load(ROOT / "data/real_accounts.jsonl")
    sets.append(atlas("23 accounts written from real judgments", real,
                      jload(ROOT / "results/candidates/answers_parisima-1927_real.json"), True))

    totals = {}
    for s in sets:
        for c, n in s["by_cause"].items():
            totals[c] = totals.get(c, 0) + n
    doc = {"reader": "PARISIMA 4B, verified 1,927 rows (released)", "sets": sets, "by_cause_all_sets": totals}
    (ROOT / "results/error_atlas.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")

    L = ["# Every error the released reader makes, classified", "",
         "Produced by `python eval/error_atlas.py` from the saved answers; no model and no network. For every account the",
         "reader gets wrong, the case file it wrote is compared with the gold case file field by field and the **first**",
         "thing that differs is reported. The order is the order in which a difference decides the answer: the article",
         "fixes the period, the start event fixes what the clock runs from, and so on down to the events. \"Engine",
         "disagreed\" means the case file matches the gold exactly, so whatever went wrong was not the reader's doing.", ""]
    L += ["| Cause | What it means | Errors across all three sets |", "|---|---|---|"]
    for key, what in ORDER:
        if totals.get(key):
            L.append(f"| **{key}** | {what} | {totals[key]} |")
    L.append("")
    for s in sets:
        L += [f"## {s['set']}", "",
              f"{s['errors_total']} errors in {s['n']} accounts; {s['dangerous_total']} of them dangerous "
              f"(a deadline later than the law allows)."]
        if s["guard"]:
            g = s["guard"]
            L.append(f"The grounding guard held {g['held_back']} answers back for a lawyer, {g['of_those_wrong']} of "
                     f"them wrong, so **{g['errors_that_reached_the_lawyer']} of the {s['errors_total']} errors reached "
                     f"the lawyer as a deadline**.")
        L += ["", "| Cause | Errors |", "|---|---|"]
        for key, _ in ORDER:
            if s["by_cause"].get(key):
                L.append(f"| {key} | {s['by_cause'][key]} |")
        L += ["", "| Account | Language | Cause | Gold article | Article read | Gold last day | Last day given | Dangerous | Reached the lawyer |",
              "|---|---|---|---|---|---|---|---|---|"]
        for e in s["errors"]:
            reached = "-" if e["reached_the_lawyer"] is None else ("yes" if e["reached_the_lawyer"] else "no, held")
            L.append(f"| `{e['id']}` | {e['lang'] or '-'} | {e['cause']} | {e['gold_article']} | "
                     f"{e['read_article'] or '-'} | {e['gold_last_day'] or 'ask'} | {e['read_last_day'] or 'ask'} | "
                     f"{'yes' if e['dangerous'] else 'no'} | {reached} |")
        L.append("")
    (ROOT / "results/error_atlas.md").write_text("\n".join(L), encoding="utf-8")
    print("wrote results/error_atlas.json and results/error_atlas.md")
    for s in sets:
        print(f"  {s['n']:4d}  {s['errors_total']:3d} errors  {s['dangerous_total']} dangerous  {s['set']}")
    print("  causes:", dict(sorted(totals.items(), key=lambda x: -x[1])))


if __name__ == "__main__":
    main()
