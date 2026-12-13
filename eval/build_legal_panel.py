"""Builds the statute-grounded audit panel: claims about the PARISIMA Reckoner that independent large models check.

PARISIMA has no practising lawyer's sign-off. This panel is NOT a substitute for one, and is never called one. It is an
adversarial check: every rule the Reckoner applies, and a sample of its worked answers, is put to several independent
large models with the text of the law, and each must AGREE, DISAGREE or say UNSURE with a cited reason. Every
disagreement is then resolved by hand against the Act and recorded in results/legal_panel.md, and the Reckoner is fixed
if the panel is right.

Writes eval/legal_panel_jobs.jsonl: {"id", "kind", "claim", "instructions"}.
Usage: python3 eval/build_legal_panel.py
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from reckoner import reckon  # noqa: E402

INSTRUCTIONS = """You are auditing a deterministic calculator for the Indian Limitation Act, 1963 (with the Supreme Court's order of 10 January 2022 in Suo Motu Writ Petition (C) No. 3 of 2020, which excludes 15.03.2020 to 28.02.2022 from limitation, and gives 90 days from 01.03.2022 where less remained).
Judge ONLY whether the statement below is legally correct under that law as Indian courts apply it. Be strict: if any part is wrong, disagree.
Answer in exactly this form:
VERDICT: AGREE | DISAGREE | UNSURE
REASON: at most 80 words, citing the section or Schedule article that decides it.
If you DISAGREE, say what the correct rule or answer is."""

RULES = [
    ("A14", "Article 14: a suit for the price of goods sold and delivered, where no fixed period of credit is agreed, must be filed within 3 years from the date of delivery of the goods."),
    ("A15", "Article 15: a suit for the price of goods sold and delivered to be paid for after the expiry of a fixed period of credit must be filed within 3 years from when the period of credit expires."),
    ("A18", "Article 18: a suit for the price of work done at the defendant's request, where no time has been fixed for payment, must be filed within 3 years from when the work is done."),
    ("A19", "Article 19: a suit for money payable for money lent must be filed within 3 years from when the loan is made."),
    ("A21", "Article 21: a suit for money lent under an agreement that it shall be payable on demand must be filed within 3 years from when the loan is made, not from the demand."),
    ("A22", "Article 22: a suit for money deposited under an agreement that it shall be payable on demand must be filed within 3 years from when the demand is made."),
    ("A52", "Article 52: a suit for arrears of rent must be filed within 3 years from when the arrears become due."),
    ("A54", "Article 54: a suit for specific performance of a contract must be filed within 3 years from the date fixed for performance, or, if no date is fixed, from when the plaintiff has notice that performance is refused."),
    ("A55", "Article 55: a suit for compensation for breach of any contract not specially provided for must be filed within 3 years from when the contract is broken."),
    ("A59", "Article 59: a suit to cancel or set aside an instrument or decree or to rescind a contract must be filed within 3 years from when the facts entitling the plaintiff to that relief first become known to him."),
    ("A65", "Article 65: a suit for possession of immovable property based on title must be filed within 12 years from when the possession of the defendant becomes adverse to the plaintiff."),
    ("A113", "Article 113: any suit for which no period is provided elsewhere in the Schedule must be filed within 3 years from when the right to sue accrues."),
    ("A116a", "Article 116(a): an appeal under the Code of Civil Procedure to a High Court must be filed within 90 days from the date of the decree or order."),
    ("A116b", "Article 116(b): an appeal under the Code of Civil Procedure to any court other than a High Court must be filed within 30 days from the date of the decree or order."),
    ("A123", "Article 123: an application to set aside a decree passed ex parte must be made within 30 days from the date of the decree, or, where the summons or notice was not duly served, from when the applicant had knowledge of the decree."),
    ("A137", "Article 137: an application for which no period is provided elsewhere (including an application under Section 7 or 9 of the Insolvency and Bankruptcy Code, 2016, or under Section 11 of the Arbitration and Conciliation Act, 1996) must be made within 3 years from when the right to apply accrues."),
    ("S3", "Section 3: a suit, appeal or application made after the prescribed period must be dismissed, even if limitation has not been set up as a defence."),
    ("S4", "Section 4: if the prescribed period expires on a day when the court is closed, the suit, appeal or application may be filed on the day the court reopens."),
    ("S5", "Section 5: delay may be condoned for appeals and applications (other than applications under Order XXI of the CPC) on sufficient cause, but Section 5 never applies to suits."),
    ("S6", "Sections 6 and 8: if the person entitled to sue is a minor when the period would begin, he may sue within the same period after the disability ends, but this cannot extend the period beyond three years from the end of the disability."),
    ("S12a", "Section 12(1): in computing the period of limitation, the day from which the period is to be reckoned is excluded."),
    ("S12b", "Section 12(2): for an appeal, the day the judgment was pronounced and the time requisite for obtaining a copy of the decree appealed from are excluded."),
    ("S14", "Section 14: the time during which the plaintiff was prosecuting, with due diligence and in good faith, a civil proceeding in a court which from defect of jurisdiction was unable to entertain it is excluded from the period of limitation for a suit."),
    ("S18", "Section 18: an acknowledgment of liability made in writing and signed by the party against whom the right is claimed, before the expiry of the prescribed period, starts a fresh period of limitation from the date it was signed; an oral or unsigned acknowledgment does not."),
    ("S18b", "Section 18: an acknowledgment signed after the period of limitation has already expired does not revive the claim."),
    ("S19", "Section 19: where a payment on account of a debt is made before the expiry of the prescribed period, and the acknowledgment of the payment appears in the handwriting of, or in a writing signed by, the person making the payment, a fresh period is computed from the payment; a cash payment with nothing in writing does not restart time."),
    ("COV1", "Under the Supreme Court's order of 10.01.2022, the period from 15.03.2020 to 28.02.2022 is excluded for all judicial and quasi-judicial proceedings; the balance left on 15.03.2020 runs again from 01.03.2022, and where it would expire between 15.03.2020 and 28.02.2022, or less than 90 days remain, the party has at least 90 days from 01.03.2022."),
    ("D1", "A legal notice or a demand letter sent by the creditor does not, by itself, extend or restart the period of limitation for a suit to recover a loan under Article 19."),
    ("D2", "A letter from the debtor that denies liability is not an acknowledgment under Section 18, so it does not start a fresh period."),
    ("D3", "Mediation talks or settlement meetings that produce no signed document do not extend the period of limitation for a suit."),
    ("D4", "For a year-based period, the last day falls on the same calendar date as the start date, the start day itself being excluded: a period of 3 years from 15.06.2018 ends on 15.06.2021."),
]


def main():
    rng = random.Random(11)
    jobs = [{"id": "rule:" + k, "kind": "rule", "claim": c, "instructions": INSTRUCTIONS} for k, c in RULES]
    rows = [json.loads(l) for l in open(ROOT / "data/gold_cases_3000.jsonl", encoding="utf-8")]
    decided = [r for r in rows if r["label"]["status"] == "decided"]
    by_art = {}
    for r in decided:
        by_art.setdefault(r["case"]["article"], []).append(r)
    picked = []
    for art, rs in sorted(by_art.items()):
        rs = rs[:]
        rng.shuffle(rs)
        with_ev = [r for r in rs if r["case"]["events"]][:4]
        picked += with_ev + [r for r in rs if not r["case"]["events"]][:4]
    for r in picked:
        res = reckon(r["case"]).to_dict()
        c = r["case"]
        facts = [f"Proceeding: {c['proceeding']}; article applied: {c['article']}.",
                 f"Start event: {c['start_event']['type'].replace('_', ' ')} on {c['start_event']['date']}."]
        for e in c["events"]:
            facts.append(f"Event: {e['type'].replace('_', ' ')} on {e['date']}" + (f", ending {e['end_date']}" if e.get('end_date') else "") + ".")
        facts.append(f"Filed on {c['filing_date']}." if c["filing_date"] else f"Not filed yet; today is {c['as_of_date']}.")
        claim = ("Given these facts (court holidays other than Sundays are ignored):\n" + "\n".join(facts) +
                 f"\nThe calculator concludes: last day to file {res['last_day']}, verdict '{res['verdict']}'.\nIts reasoning: " +
                 " ".join(res["reasons"]))
        jobs.append({"id": "case:" + r["id"], "kind": "case", "claim": claim, "instructions": INSTRUCTIONS})
    out = ROOT / "eval/legal_panel_jobs.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for j in jobs:
            f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print("rules", len(RULES), "cases", len(picked), "->", out)


if __name__ == "__main__":
    main()
