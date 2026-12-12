"""Builds docs/lawyer_review_sheet.md: 20 English test accounts with the limitation note PARISIMA writes for each,
chosen to cover every kind of rule (suits, appeals, applications, late and in time, restarts, exclusions, the
COVID-19 order, a missing fact), and a box for a lawyer to mark each note correct, partly correct or wrong."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from note import limitation_note
from reckoner import reckon

rows = [json.loads(l) for l in open(ROOT / "data/test_299.jsonl", encoding="utf-8") if json.loads(l)["lang"] == "en"]
def kind(r):
    c, rk = r["case"], reckon(r["case"]).to_dict()
    ev = sorted({e["type"] for e in c["events"]})
    return (c["proceeding"], r["label"].get("verdict") or "ask", ev[0] if ev else "", "covid" in rk["flags"])
picked, seen = [], set()
for r in rows:                       # first pass: one case per distinct kind
    k = kind(r)
    if k not in seen:
        seen.add(k); picked.append(r)
for r in rows:                       # fill to 20 with different articles
    if len(picked) >= 20: break
    if r not in picked and r["case"]["article"] not in {p["case"]["article"] for p in picked[-6:]}:
        picked.append(r)
picked = picked[:20]
out = ["# PARISIMA: limitation notes for expert review", "",
       "Thank you for reviewing these. Each item has a client's account (written for testing, not a real client) and the limitation note PARISIMA computed from it under the Limitation Act, 1963.",
       "For each one, please mark **Correct**, **Partly correct** or **Wrong**, and add a line on anything wrong or missing (the article chosen, the start of time, an exclusion, the last day, the advice on what to do).", "",
       "Reviewer name (or 'anonymous'): ________________  Designation: ________________  Date: ________", ""]
for i, r in enumerate(picked, 1):
    out += [f"## {i}. Case {r['id']}", "", "**Client's account**", "", "> " + r["story"].replace("\n", "\n> "), "",
            "**PARISIMA's note**", "", limitation_note(r["case"], r["story"]).replace("# Limitation note", "").strip(), "",
            "**Your assessment:**  [ ] Correct   [ ] Partly correct   [ ] Wrong", "", "Comments: ______________________________________________", "", "---", ""]
(ROOT / "docs/lawyer_review_sheet.md").write_text("\n".join(out), encoding="utf-8")
print("cases:", len(picked), "| kinds:", sorted({kind(r)[:2] for r in picked}))
