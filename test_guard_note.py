"""Tests for the grounding guard (guard.py) and the limitation note (note.py)."""
import json
from guard import check, account_dates, names_high_court
from note import limitation_note

rows = [json.loads(l) for l in open("data/test_299.jsonl", encoding="utf-8")]
ok = 0

def t(name, cond):
    global ok
    assert cond, name
    ok += 1
    print("ok  ", name)

t("no gold case file is flagged (0 of 299)", all(check(r["case"], r["story"])["ok"] for r in rows))
real = [c for c in json.load(open("data/real_cases_v1.json")) if c.get("account") and c.get("case")]
t(f"no real-judgment case file is flagged ({len(real)} accounts)", all(check(c["case"], c["account"])["ok"] for c in real))

app_b = next(r for r in rows if r["case"]["article"] == "116(b)")
t("116(b) appeal relabelled 116(a) without the High Court in the account is flagged",
  not check(dict(app_b["case"], article="116(a)"), app_b["story"])["ok"])
app_a = next(r for r in rows if r["case"]["article"] == "116(a)")
t("116(a) appeal relabelled 116(b) while the account names the High Court is flagged",
  not check(dict(app_a["case"], article="116(b)"), app_a["story"])["ok"])

r0 = next(r for r in rows if r["case"]["start_event"]["date"] and r["label"]["status"] != "ask")
d = r0["case"]["start_event"]["date"]
moved = d[:-2] + ("%02d" % (int(d[-2:]) % 28 + 1))
bad = json.loads(json.dumps(r0["case"])); bad["start_event"]["date"] = moved
t("an invented start date is flagged", not check(bad, r0["story"])["ok"])

mr = next(r for r in rows if r["lang"] == "mr")
deva = mr["story"].translate(str.maketrans("0123456789", "०१२३४५६७८९"))
t("dates written in Devanagari digits are still recognised", check(mr["case"], deva)["ok"])
t("month-name dates are recognised", {"2017-03-29", "2017-02-11"} <= account_dates("today, 29th March 2017 ... on 11 February 2017"))
t("Indic month names are recognised", "2021-03-12" in account_dates("12 मार्च 2021") and "2021-03-12" in account_dates("12 மார்ச் 2021"))
t("Gujarati, Punjabi and Urdu dates and digits are recognised",
  {"2023-08-12"} <= account_dates("૧૨ ઓગસ્ટ ૨૦૨૩") and {"2025-12-03"} <= account_dates("3 ਦਸੰਬਰ 2025")
  and {"2024-07-15"} <= account_dates("۱۵ جولائی ۲۰۲۴"))
t("Malayalam, Odia and Assamese dates and digits are recognised",
  {"2023-08-12"} <= account_dates("൧൨ ഓഗസ്റ്റ് ൨൦൨൩") and {"2021-03-05"} <= account_dates("5 മാർച്ച് 2021")
  and {"2023-08-12"} <= account_dates("୧୨ ଅଗଷ୍ଟ ୨୦୨୩") and {"2024-11-03"} <= account_dates("৩ নৱেম্বৰ ২০২৪"))
t("Santali, Manipuri, Nepali and Sindhi digits and months are recognised",
  {"2023-08-12"} <= account_dates("᱑᱒-᱐᱘-᱒᱐᱒᱓") and {"2023-08-12"} <= account_dates("꯱꯲/꯰꯸/꯲꯰꯲꯳")
  and {"2022-12-04"} <= account_dates("४ डिसेम्बर २०२२") and {"2021-08-15"} <= account_dates("15 آگسٽ 2021"))
t("native ordinal day endings are recognised (Gujarati 13મી, Bengali ২১শে, 5ই)",
  {"2026-09-13"} <= account_dates("13મી સપ્ટેમ્બર 2026") and {"2023-02-21"} <= account_dates("২১শে ফেব্রুয়ারি ২০২৩")
  and {"2021-03-05"} <= account_dates("৫ই মার্চ ২০২১") and {"2020-01-01"} <= account_dates("1લી જાન્યુઆરી 2020"))
t("the High Court is recognised in Malayalam, Odia and Assamese",
  all(names_high_court(x) for x in ("ഹൈക്കോടതിയിൽ അപ്പീൽ", "ହାଇକୋର୍ଟରେ ଅପିଲ", "হাইকোৰ্টত আপীল")))
t("the High Court is recognised in Gujarati, Punjabi and Urdu",
  all(names_high_court(x) for x in ("હાઈકોર્ટમાં અપીલ", "ਹਾਈ ਕੋਰਟ ਵਿੱਚ", "ہائی کورٹ میں")))

late_suits = [r for r in rows if r["case"]["proceeding"] == "suit" and r["label"].get("verdict") in ("late", "expired")]
late_other = [r for r in rows if r["case"]["proceeding"] != "suit" and r["label"].get("verdict") in ("late", "expired")]
t(f"notes for late suits never offer Section 5 condonation ({len(late_suits)} cases)",
  all("does not apply to suits" in limitation_note(r["case"]) and "application under Section 5" not in limitation_note(r["case"]) for r in late_suits))
t(f"notes for late appeals and applications offer Section 5 condonation ({len(late_other)} cases)",
  all("application under Section 5" in limitation_note(r["case"]) for r in late_other))
t("a flagged case file gives no deadline, only the facts to confirm",
  "Last day" not in limitation_note(bad, r0["story"]) and "Facts to confirm" in limitation_note(bad, r0["story"]))
ask = next(r for r in rows if r["label"]["status"] == "ask")
t("a case with a missing date gives questions, not a deadline", "A fact is missing" in limitation_note(ask["case"]) and "Last day" not in limitation_note(ask["case"]))
ext = [r for r in rows if r["label"]["status"] != "ask" and any(e["type"] in ("prior_proceeding_wrong_court", "acknowledgment_signed", "part_payment_with_written_record") for e in r["case"]["events"])]
t(f"every note that relies on s.14, s.18 or s.19 lists that section's conditions ({len(ext)} cases)",
  all(all(("**" + {"prior_proceeding_wrong_court": "Section 14", "acknowledgment_signed": "Section 18", "part_payment_with_written_record": "Section 19"}[e["type"]] + "**") in limitation_note(r["case"])
          for e in r["case"]["events"] if e["type"] in ("prior_proceeding_wrong_court", "acknowledgment_signed", "part_payment_with_written_record")) for r in ext))
print(f"{ok} guard and note checks passed")
