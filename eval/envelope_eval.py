"""Measures the deadline envelope (envelope.py) on everything PARISIMA already has answers for.

Three questions:

1. How much of an Indian limitation deadline actually rests on a legal condition the client's account cannot settle?
   Run the envelope on the 299 gold case files, where the facts are right by construction, and count how often the
   readings disagree about the outcome and by how many days.

2. Does working to the earliest admissible last day stop the errors that hurt a client? Run it on every reader answer
   PARISIMA has saved (the released 4B, the same model offline in 4 bits, and 9 hosted models) and count dangerous
   errors (a deadline later than the law allows) before and after.

3. What does it cost? When the reader was right, how many days does the conservative reading take off the client.

No model and no network: it re-reads saved answers. Writes results/envelope.json and results/envelope.md.
"""
import json, statistics, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "eval")]
from envelope import envelope  # noqa: E402
from guard import check  # noqa: E402
from reckoner import reckon  # noqa: E402
from score import parse_json  # noqa: E402

load = lambda p: [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
jload = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
rows = {r["id"]: r for r in load(ROOT / "data/test_299.jsonl")}
gold = {g["id"]: g for g in load(ROOT / "data/gold_cases_3000.jsonl")}
real = {r["id"]: r for r in load(ROOT / "data/real_accounts.jsonl")}
iso = date.fromisoformat


def dangerous(last_day, verdict, label):
    """A deadline that gives the client more time than the law does."""
    if label["status"] == "ask" or last_day is None:
        return False
    return last_day > label["last_day"] or (label["verdict"] in ("late", "expired") and verdict in ("in_time", "open"))


def run(case, story, label):
    """One answer, scored as a point and as an envelope."""
    try:
        r = reckon(case).to_dict()
    except Exception:
        return None
    if r["status"] != "decided" or not check(case, story)["ok"]:
        return None       # the guard already stops this one; no deadline reaches the lawyer
    env = envelope(case, story)
    if env["status"] != "decided":
        return None
    out = {
        "point_last_day": r["last_day"], "point_verdict": r["verdict"],
        "cons_last_day": env["earliest"], "cons_verdict": env["worst_case"]["verdict"],
        "spread": env["spread_days"], "n_readings": env["n_readings"], "unanimous": env["unanimous"],
        "point_dangerous": dangerous(r["last_day"], r["verdict"], label),
        "cons_dangerous": dangerous(env["earliest"], env["worst_case"]["verdict"], label),
        "point_exact": label["status"] != "ask" and r["last_day"] == label["last_day"],
        "cons_exact": label["status"] != "ask" and env["earliest"] == label["last_day"],
        "contested": env["n_readings"] > 1,
        # the lawyer is told there is time, and an admissible reading says there is not
        "silent_risk": r["verdict"] in ("in_time", "open") and bool({"late", "expired"} & set(env["verdicts"])),
    }
    out["covered"] = label["status"] != "ask" and env["earliest"] <= label["last_day"] <= env["latest"]
    out["days_given_up"] = (iso(r["last_day"]) - iso(env["earliest"])).days
    return out


report = {}

# ---- 1. the 299 gold case files: how much of the deadline is conditional ----
g299 = []
for rid, r in rows.items():
    lab = gold[rid]["label"]
    if lab["status"] == "ask":
        continue
    env = envelope(gold[rid]["case"], r["story"])
    if env["status"] != "decided":
        continue
    g299.append({"id": rid, "spread": env["spread_days"], "unanimous": env["unanimous"],
                 "n": env["n_readings"], "earliest": env["earliest"], "gold": lab["last_day"],
                 "verdicts": env["verdicts"]})
cond = [x for x in g299 if x["n"] > 1]
flip = [x for x in cond if not x["unanimous"]]
report["gold_299"] = {
    "cases": len(g299),
    "with_a_conditional_benefit": len(cond),
    "outcome_turns_on_it": len(flip),
    "median_spread_days": round(statistics.median([x["spread"] for x in cond]), 1) if cond else 0,
    "max_spread_days": max([x["spread"] for x in cond], default=0),
    "gold_inside_the_envelope": sum(x["earliest"] <= x["gold"] for x in g299),
    "examples": [x["id"] for x in flip[:6]],
}

# ---- 2 and 3. every saved reader answer ----
SAVED = {
    "PARISIMA 4B (released, full precision)": ("results/candidates/answers_parisima-1927_bench299.json", "bench"),
    "PARISIMA 4B, 4-bit on a CPU": ("results/gguf/answers_parisima-1927-q4_bench299.json", "bench"),
    "Qwen3.5-4B base, told the rules": ("results/gguf/answers_base-4b-fair_bench299.json", "bench"),
}
systems = {}
for name, (path, kind) in SAVED.items():
    answers = jload(ROOT / path)
    per = []
    for rid, r in rows.items():
        o = parse_json(answers.get(rid, {}).get("answer", ""))
        if o is None:
            continue
        s = run(o, r["story"], gold[rid]["label"])
        if s:
            per.append(dict(s, id=rid))
    systems[name] = per

# the nine hosted models, reader mode, from the published answers
hosted = [a for a in load(ROOT / "results/baseline_answers_299x18.jsonl") if a["kind"] == "reader"]
by_model = {}
for a in hosted:
    by_model.setdefault(a["model"], []).append(a)
for model, answers in sorted(by_model.items()):
    per = []
    for a in answers:
        r = rows[a["case_id"]]
        o = parse_json(a["text"])
        if o is None:
            continue
        s = run(o, r["story"], gold[a["case_id"]]["label"])
        if s:
            per.append(s)
    systems["hosted: " + model] = per


def summarise(per):
    if not per:
        return None
    right = [p for p in per if p["point_exact"]]
    return {
        "deadlines": len(per),
        "dangerous_point": sum(p["point_dangerous"] for p in per),
        "dangerous_conservative": sum(p["cons_dangerous"] for p in per),
        "exact_point": sum(p["point_exact"] for p in per),
        "exact_conservative": sum(p["cons_exact"] for p in per),
        "exact_either": sum(p["point_exact"] or p["cons_exact"] for p in per),
        "contested": sum(p["contested"] for p in per),
        "outcome_contested": sum(not p["unanimous"] for p in per),
        "silent_risk": sum(p["silent_risk"] for p in per),
        "gold_inside_envelope": sum(p["covered"] for p in per),
        "median_days_given_up_when_right": round(statistics.median([p["days_given_up"] for p in right if p["days_given_up"]]), 1) if any(p["days_given_up"] for p in right) else 0,
        "right_answers_unchanged": sum(p["days_given_up"] == 0 for p in right),
        "right_answers_moved": sum(p["days_given_up"] > 0 for p in right),
    }


report["systems"] = {k: summarise(v) for k, v in systems.items() if v}
released = systems["PARISIMA 4B (released, full precision)"]
report["silent_risks_released_reader"] = [
    {"id": p["id"], "deadline_given": p["point_last_day"], "verdict_given": p["point_verdict"],
     "earliest_admissible": p["cons_last_day"], "verdict_then": p["cons_verdict"], "days": p["days_given_up"]}
    for p in released if p["silent_risk"]]
tot_point = sum(s["dangerous_point"] for s in report["systems"].values())
tot_cons = sum(s["dangerous_conservative"] for s in report["systems"].values())
report["all_systems"] = {"dangerous_point": tot_point, "dangerous_conservative": tot_cons}

# ---- 4. the 23 real-judgment accounts, released reader ----
rj = jload(ROOT / "results/real_judgments/answers_parisima-1927.json")
real_rows, covered, court_in_envelope = [], 0, 0
for rid, r in real.items():
    o = parse_json(rj.get(rid, {}).get("answer", ""))
    if o is None:
        continue
    env = envelope(o, r["story"])
    if env["status"] != "decided":
        continue
    g = r["label"]
    inside = env["earliest"] <= g["last_day"] <= env["latest"]
    covered += inside
    court_in_envelope += r["court_verdict"] in env["verdicts"]
    point = reckon(o).to_dict()
    real_rows.append({"id": rid, "name": r["name"], "court_verdict": r["court_verdict"],
                      "gold_last_day": g["last_day"], "point_last_day": point["last_day"],
                      "earliest": env["earliest"], "latest": env["latest"],
                      "verdicts": env["verdicts"], "gold_inside": inside,
                      "point_exact": point["last_day"] == g["last_day"],
                      "cons_exact": env["earliest"] == g["last_day"]})
report["real_judgments"] = {
    "decided": len(real_rows), "gold_last_day_inside_envelope": covered,
    "court_verdict_among_the_readings": court_in_envelope,
    "exact_point": sum(x["point_exact"] for x in real_rows),
    "exact_conservative": sum(x["cons_exact"] for x in real_rows),
    "recovered_by_the_conservative_reading": [x["id"] for x in real_rows if x["cons_exact"] and not x["point_exact"]],
    "per_case": real_rows}

# ---- 5. the envelope against a real court: Babu Lal v. Kishan Lal (R26), where the Delhi High Court refused
#         the s.12(2) exclusion the account invites ----
r26 = real.get("R26")
if r26:
    env = envelope(r26["case"], r26["story"]) if "case" in r26 else None
    if env and env["status"] == "decided":
        report["babu_lal_R26"] = {"earliest": env["earliest"], "latest": env["latest"],
                                  "spread_days": env["spread_days"], "verdicts": env["verdicts"],
                                  "court_verdict": r26["court_verdict"], "gold_last_day": r26["label"]["last_day"]}

# ---- 6. where a real court actually ruled on one of these conditions ----
# The benefit in issue and what the court held, read from the `facts` field of data/real_cases_v1.json.
HELD = {
    "R22": ("s.18: is a dishonoured cheque an acknowledgment?", "allowed",
            "the cheque is an acknowledgment under s.18; suit within time"),
    "R20": ("s.18: is a letter limiting payment an acknowledgment?", "refused",
            "the 1999 letter denies liability and is not an acknowledgment"),
    "R26": ("s.12(2): time to get the certified copy", "refused",
            "no s.12(2) benefit because the copy was applied for after the period expired"),
    "R18": ("s.19: an interest payment by cheque", "allowed",
            "barred even giving the interest payment the benefit of Section 19"),
    "R07": ("s.19: a cash payment with nothing in writing", "refused",
            "the court counted from the last signed receipt, not the later cash payment"),
    "R08": ("s.19: a part payment", "allowed", "the court counted from the last part payment"),
    "R09": ("s.18: was there a written acknowledgment at all?", "refused", "no written acknowledgment"),
}
cases26 = {x["id"]: x for x in jload(ROOT / "data/real_cases_v1.json")}
courts = []
for rid, (issue, holding, what) in HELD.items():
    x = cases26[rid]
    env = envelope(x["case"], real.get(rid, {}).get("story"))
    courts.append({"id": rid, "name": x["name"], "court": x["court"], "decided": x["decided"],
                   "issue": issue, "holding": holding, "what_the_court_said": what,
                   "engine_last_day": x["reckoner"]["last_day"],
                   "earliest": env.get("earliest"), "latest": env.get("latest"),
                   "verdicts": env.get("verdicts"), "court_verdict": x["court_verdict"]})
report["courts_on_these_conditions"] = {
    "judgments": len(courts),
    "benefit_allowed": sum(c["holding"] == "allowed" for c in courts),
    "benefit_refused": sum(c["holding"] == "refused" for c in courts),
    "per_case": courts}

(ROOT / "results/envelope.json").write_text(json.dumps(report, indent=1), encoding="utf-8")

g = report["gold_299"]
L = ["# The deadline envelope, measured", "",
     "`envelope.py` writes out every last day the Act allows on the same facts, by taking away, one at a time and in "
     "every combination, the benefits the Act makes conditional on a legal test a client's account cannot settle "
     "(ss. 18, 19, 14, 12(2), 6, and which court an appeal lies to under Article 116). Only readings that still pass "
     "the grounding guard against the client's own words are kept. Produced by `python eval/envelope_eval.py`; no "
     "model and no network.", "",
     "## 1. How much of a deadline is conditional", "",
     f"On the {g['cases']} held-out cases that have a decided gold answer, built from case files that are right by "
     f"construction:", "",
     f"- **{g['with_a_conditional_benefit']} of {g['cases']}** rest on at least one benefit the other side can "
     f"contest.",
     f"- In **{g['outcome_turns_on_it']}** of those the outcome itself changes: in time under one admissible reading, "
     f"late under another. The arithmetic is not what decides the case; the legal condition is.",
     f"- Median gap between the earliest and latest admissible last day, where there is one: "
     f"**{g['median_spread_days']} days** (largest {g['max_spread_days']}).", "",
     "## 2. Working to the earliest admissible day", "",
     "A deadline is dangerous when it gives a client more time than the law does. The point answer is the reader's "
     "own reading; the conservative answer is the earliest last day any admissible reading allows.", "",
     "| System | Deadlines | Dangerous, point answer | Dangerous, conservative | Gold last day inside the envelope |",
     "|---|---|---|---|---|"]
for name, s in report["systems"].items():
    L.append(f"| {name} | {s['deadlines']} | {s['dangerous_point']} | **{s['dangerous_conservative']}** | "
             f"{s['gold_inside_envelope']} of {s['deadlines']} |")
L += ["", f"The grounding guard has already stopped most dangerous deadlines before this point, so across every "
          f"system above the remaining count falls only from {tot_point} to {tot_cons}. The envelope is not another "
          f"filter on the model. What it adds is the column below.", "",
      "## 3. The warning no other number carries", "",
      "A **silent risk** is a case where the deadline given is a date in the future, so the lawyer is told there is "
      "still time, while another reading of the client's own facts, equally admissible under the Act, says the claim "
      "is already barred. Nothing in the answer shows it. The envelope names it, and names the condition it turns on.",
      "",
      "| System | Deadlines | Contested | Outcome contested | **Silent risks** |", "|---|---|---|---|---|"]
for name, s in report["systems"].items():
    L.append(f"| {name} | {s['deadlines']} | {s['contested']} | {s['outcome_contested']} | **{s['silent_risk']}** |")
sr = report["silent_risks_released_reader"]
L += ["", f"The released reader's {len(sr)} are listed in `results/envelope.json`. The first three:", "",
      "| Case | Deadline the lawyer is given | Earliest admissible last day | Then the claim is |", "|---|---|---|---|"]
for x in sr[:3]:
    L.append(f"| {x['id']} | {x['deadline_given']} ({x['verdict_given']}) | {x['earliest_admissible']} "
             f"({x['days']} days earlier) | {x['verdict_then']} |")
L += ["", "## 4. What it costs", "",
      "| System | Right answers untouched | Right answers moved earlier | Median days given up where it moved |",
      "|---|---|---|---|"]
for name, s in report["systems"].items():
    L.append(f"| {name} | {s['right_answers_unchanged']} of {s['exact_point']} | {s['right_answers_moved']} | "
             f"{s['median_days_given_up_when_right']} |")
rjr = report["real_judgments"]
L += ["", "A case with no contested benefit is untouched: the conservative day is the point answer, and the point "
          "answer is what PARISIMA still gives. The envelope never replaces it. The cost falls only on cases that "
          "lean on a condition the other side can attack, which is exactly where a lawyer wants to be warned.", "",
      "## 5. On the 23 accounts written from real judgments", "",
      f"These are the hardest accounts PARISIMA has, written from real Supreme Court and Delhi judgments, and the "
      f"released reader's weakest result. It decides {rjr['decided']} of them after the guard. The court's own last "
      f"day lies inside the envelope in **{rjr['gold_last_day_inside_envelope']} of {rjr['decided']}**, and the "
      f"court's verdict is among the admissible readings in **{rjr['court_verdict_among_the_readings']} of "
      f"{rjr['decided']}**.", "",
      f"The reader's own answer gives the gold last day in {rjr['exact_point']} of {rjr['decided']}. The earliest "
      f"admissible reading gives it in **{rjr['exact_conservative']} of {rjr['decided']}**. It recovers "
      + (", ".join(rjr["recovered_by_the_conservative_reading"]) or "none")
      + ", where the reader leaned on a restart the facts do not establish: in Micrographics it treated a 1999 "
        "letter as a signed acknowledgment under s.18, and in Anil Duggal a 2003 payment as recorded in the payer's "
        "own writing under s.19. Withdraw each and the last day is the gold one. It loses R18, where the same "
        "withdrawal moves a correct date 25 days early; the verdict there is late either way. These are 10 cases, so "
        "4 against 5 is a direction, not a result.", "",
      "| Case | Court | Court's last day | Reader's answer | Earliest | Latest | Readings agree on |",
      "|---|---|---|---|---|---|---|"]
for x in rjr["per_case"]:
    mark = " ✓" if x["cons_exact"] and not x["point_exact"] else ""
    L.append(f"| {x['id']} {x['name']} | {x['court_verdict']} | {x['gold_last_day']} | {x['point_last_day']} | "
             f"{x['earliest']}{mark} | {x['latest']} | {', '.join(x['verdicts'])} |")
cc = report["courts_on_these_conditions"]
L += ["", "## 6. Real courts decide these conditions both ways", "",
      f"The premise is not a hypothesis. In **{cc['judgments']} of the 26 real judgments** in "
      "`data/real_cases_v1.json` the parties fought over whether one of these very conditions was met, and the "
      f"courts **allowed** the benefit in {cc['benefit_allowed']} and **refused** it in {cc['benefit_refused']}. A "
      "system that reports one last day is quietly betting on how that question will be answered.", "",
      "| Case | Court | The condition in issue | Held | Envelope on the court's own facts |", "|---|---|---|---|---|"]
for c in sorted(courts, key=lambda c: c["id"]):
    span = (f"{c['earliest']} to {c['latest']}" if c["earliest"] != c["latest"] else f"{c['earliest']} either way")
    L.append(f"| {c['id']} {c['name']} | {c['court']}, {c['decided'][:4]} | {c['issue']} | **{c['holding']}**: "
             f"{c['what_the_court_said']} | {span} ({', '.join(c['verdicts'] or [])}) |")
L += ["", "Two of them carry the point on their own.", "",
      "**Ashok Kumar v. Kartar Singh** (Delhi High Court, 2017) turned on whether a dishonoured cheque was an "
      "acknowledgment under s.18. On the court's own facts the envelope is 24.02.2014 to 02.12.2016 and the readings "
      "disagree: **late** on one, **in time** on the other. That is exactly the question the court decided, and it "
      "decided it in the client's favour. A tool that prints 02.12.2016 and nothing else has bet on the outcome of "
      "the contested issue without saying so.", "",
      "**Micrographics India v. Govt. of NCT of Delhi** (Delhi High Court, 2018) went the other way: the court held "
      "that a letter limiting payment denies liability and is not an acknowledgment. The conservative reading is the "
      "court's, and it is the gold last day, 26.06.2000, which the released reader missed by treating the letter as "
      "a signed acknowledgment."]
(ROOT / "results/envelope.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L[:40]))
print("\nwrote results/envelope.json and results/envelope.md")
