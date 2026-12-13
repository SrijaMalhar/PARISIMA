"""Build model jobs for the PARISIMA pipeline.

writer jobs : a hosted model turns a gold case file into a client's story
eval jobs   : hosted models are tested on the story (baseline for the bench)
  - direct : model must give article, last day and verdict itself
  - reader : model must give the case file; the Reckoner then does the dates

Usage:
  python prompts.py writer data/gold_cases.jsonl --model deepseek-v4-flash --out data/jobs_writer.jsonl
  python prompts.py eval data/stories.jsonl --models qwen3.5-397b,deepseek-v4-flash --out data/jobs_eval.jsonl
"""
from __future__ import annotations

import argparse
import json

LANG_NAME = {"en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil", "te": "Telugu", "mr": "Marathi",
             "bn": "Bengali"}

TRIGGER_TEXT = {
    "goods_delivered": "the goods were delivered", "credit_period_expired": "the agreed credit period ended",
    "work_done": "the work was completed", "loan_made": "the money was handed over as a loan",
    "demand_made": "the depositor demanded the money back", "rent_became_due": "the unpaid rent fell due",
    "date_fixed_for_performance": "the date fixed in the agreement for completing the sale",
    "refusal_noticed": "the buyer learned the seller was refusing to complete the sale",
    "contract_broken": "the other side broke the contract", "facts_first_known": "the person first learned of the fraud",
    "possession_became_adverse": "the occupant started holding the property openly against the owner",
    "right_to_sue_accrued": "the repayment fell due (or the right to sue arose) and was not honoured",
    "decree_date": "the court passed the decree", "knowledge_of_decree": "the person first came to know of the decree",
    "right_to_apply_accrued": "the right to apply arose (the other side failed to act after notice)",
}
EVENT_TEXT = {
    "acknowledgment_signed": "the other side signed a letter or document admitting the claim",
    "acknowledgment_unsigned_or_oral": "the other side only promised by phone or an unsigned message",
    "part_payment_with_written_record": "the other side paid part of the amount and gave a signed receipt or note",
    "part_payment_without_written_record": "the other side paid part of the amount in cash with nothing in writing",
    "prior_proceeding_wrong_court": "the person first filed the case in a court that could not hear it",
    "certified_copy_applied": "the person applied for a certified copy of the decree",
    "legal_disability": "the person was a minor when this began",
}
END_TEXT = {"prior_proceeding_wrong_court": "that court returned the case for want of jurisdiction",
            "certified_copy_applied": "the certified copy was ready", "legal_disability": "the person turned 18"}

WRITER_INSTRUCTIONS = """You write realistic accounts of Indian civil disputes, the way a client would tell them to a lawyer or write to a legal-aid clinic.
Rules:
- Write in {lang}. 120 to 260 words. First person or third person. Plain, natural, a little disorganised, like a real person.
- Use the people, firm, town and amount given. Add one or two ordinary details that do not matter legally (family, phone calls, how they met).
- Every date listed under DATES must appear in the text exactly as written there, character for character. Write no other dates at all (no birthdays, no other years with a day and month).
- Tell events in the order a person remembers them, not always in time order.
- If a fact says its date is NOT KNOWN, mention the event vaguely without any date.
- Never give a legal conclusion. Never use the words time-barred, limitation, Article, Section or Limitation Act (or their {lang} equivalents).
- Output only the account. No title, no notes."""


def inr(n: int) -> str:
    s = str(n)
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def facts(row: dict) -> str:
    c, ds = row["case"], row["date_strings"]
    se = c["start_event"]
    lines = [f"SITUATION: {row['scene']}.",
             f"PEOPLE: the client is {row['people'][0]}; the other side is {row['people'][1]} ({row['firm']}).",
             f"TOWN: {row['town']}. AMOUNT: Rs {inr(row['amount_inr'])}."]
    if c["article"] == "116(a)":
        lines.append("COURT: the appeal is to be filed in the High Court.")
    if c["article"] == "116(b)":
        lines.append("COURT: the appeal is to be filed in the District Court.")
    lines.append("DATES:")
    if se["date"]:
        lines.append(f"- {ds['start']}: {TRIGGER_TEXT[se['type']]}.")
    else:
        lines.append(f"- date NOT KNOWN: {TRIGGER_TEXT[se['type']]} (the client cannot remember when).")
    for e in c["events"]:
        lines.append(f"- {ds['event_' + e['type']]}: {EVENT_TEXT[e['type']]}.")
        if e.get("end_date"):
            lines.append(f"- {ds['event_' + e['type'] + '_end']}: {END_TEXT[e['type']]}.")
    if c["filing_date"]:
        lines.append(f"- {ds['filing']}: the client filed the case, appeal or application.")
    else:
        lines.append("- Nothing has been filed yet.")
    lines.append(f"- {ds['as_of']}: the day the client is telling this.")
    return "\n".join(lines)


DIRECT_INSTRUCTIONS = """You are an expert in the Indian Limitation Act, 1963. Read the client's account. Decide which article of the Schedule applies, compute the last day for filing (apply sections 4, 12, 14, 18, 19, 6 and 8 where relevant, and the Supreme Court order of 10 January 2022 excluding 15.03.2020 to 28.02.2022), and say whether the filing was or is in time.
Answer with one JSON object only:
{"article": "15", "last_day": "YYYY-MM-DD" or null, "verdict": "in_time" | "late" | "open" | "expired" | "ask", "missing": ["..."]}
Use "116(a)" for a first appeal to a High Court and "116(b)" for one to a lower court. verdict: in_time/late if a filing date is given; open/expired if nothing is filed yet (judged on the day the client speaks); ask if a date needed for the count is not in the account."""

READER_INSTRUCTIONS = """Read the client's account of an Indian civil dispute and extract a case file. Do not compute any deadline.
Answer with one JSON object only, with exactly these keys:
{"proceeding": "suit"|"appeal"|"application", "article": "<Schedule article as a string, e.g. 15, 113, 116(a)>", "claim": "<max 12 words>",
 "start_event": {"type": "<trigger type>", "date": "YYYY-MM-DD" or null},
 "events": [{"type": "<event type>", "date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD" or null, "note": "<max 12 words>"}],
 "filing_date": "YYYY-MM-DD" or null, "as_of_date": "YYYY-MM-DD", "missing_facts": ["..."]}
Trigger types: goods_delivered, credit_period_expired, work_done, loan_made, demand_made, rent_became_due, date_fixed_for_performance, refusal_noticed, contract_broken, facts_first_known, possession_became_adverse, right_to_sue_accrued, decree_date, knowledge_of_decree, right_to_apply_accrued.
Event types: acknowledgment_signed, acknowledgment_unsigned_or_oral, part_payment_with_written_record, part_payment_without_written_record, prior_proceeding_wrong_court, certified_copy_applied, legal_disability.
Dates in the account are day-month-year. If a needed date is not given, use null and name it in missing_facts."""


HARD_WRITER_INSTRUCTIONS = """You write realistic accounts of Indian civil disputes, the way a client writes to a lawyer: detailed, with the whole history, the way the facts read in a real court judgment.
Rules:
- Write in {lang}. 160 to 320 words. First person. Natural and a little disorganised, like a real person.
- Use the people, firm, town and amount given.
- Every date listed under DATES and under OTHER DATED FACTS must appear in the text exactly as written there, character for character. Weave the other dated facts in naturally; they are part of the story. Write no other full dates (day, month and year) at all.
- If a line says SAME DAY, do not write today's date again: say you are writing on the same day you filed.
- If a line says MONTH ONLY, mention it with the month and year only, never a day.
- Tell events roughly in the order a person remembers them, not always in time order.
- If a fact says its date is NOT KNOWN, mention the event vaguely without any date.
- Never give a legal conclusion. Never use the words time-barred, limitation, Article, Section or Limitation Act (or their {lang} equivalents).
- Output only the account. No title, no notes."""


def hard_facts(row: dict) -> str:
    """facts() plus the distractor events, the month-only mention and the same-day phrasing."""
    lines = facts(row).split("\n")
    if row.get("same_day"):
        lines = [l for l in lines if not l.endswith(": the day the client is telling this.")]
        lines.append(f"- SAME DAY: the client is writing on {row['date_strings']['filing']}, the same day they filed.")
    lines.append("OTHER DATED FACTS (part of the story; they must appear exactly as written):")
    for d in row["distractors"]:
        lines.append(f"- {d['string']}: {d['text']}.")
    if row.get("vague"):
        lines.append(f"- MONTH ONLY: {row['vague']}.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["writer", "eval"])
    ap.add_argument("src")
    ap.add_argument("--model", default="deepseek-v4-flash")
    ap.add_argument("--models", default="qwen3.5-397b,deepseek-v4-flash,glm-5.2,gemma-4-31b-it")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.src, encoding="utf-8")]
    n = 0
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            if a.kind == "writer":
                job = {"id": r["id"] + ":writer", "model": a.model, "max_output_tokens": 900, "temperature": 0.9,
                       "instructions": WRITER_INSTRUCTIONS.format(lang=LANG_NAME[r["lang"]]), "input": facts(r)}
                f.write(json.dumps(job, ensure_ascii=False) + "\n"); n += 1
            else:
                for m in a.models.split(","):
                    for mode, ins in (("direct", DIRECT_INSTRUCTIONS), ("reader", READER_INSTRUCTIONS)):
                        job = {"id": f"{r['id']}:{mode}:{m}", "model": m, "max_output_tokens": 1200, "temperature": 0,
                               "instructions": ins, "input": r["story"]}
                        f.write(json.dumps(job, ensure_ascii=False) + "\n"); n += 1
    print("jobs", n)


if __name__ == "__main__":
    main()
