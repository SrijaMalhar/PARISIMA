"""PARISIMA grounding guard: catch a model that invents facts before the Reckoner turns them into a deadline.

A limitation deadline is only as good as the dates it is computed from. The reader model can misread or invent a
date, and a wrong date silently produces a wrong last day. The guard checks the case file against the client's own
words, with no model involved:

  G1  every date in the case file appears in the account (any of 7 scripts; numeric, ISO or month-name forms)
  G2  the dates are in a possible order (nothing after "today", filing not before the start, events not before the start)
  G3  the Reckoner accepts the case file (known article, trigger valid for that article)
  G4  the appeal court matches the account: Article 116(a) (90 days) is only for an appeal to a High Court, so the
      account must name the High Court; Article 116(b) (30 days) must not be used when it does. Mixing these two up
      is the most common way hosted models give a client more time than the law allows.

A case file that fails any check is not turned into a deadline. The system asks the lawyer to confirm the named
fact instead. `check(case, account)` returns {"ok": bool, "problems": [...], "account_dates": [...]}.
"""
import re
from datetime import date

DIGITS = str.maketrans({**{chr(0x0966 + i): str(i) for i in range(10)},   # Devanagari (hi, mr)
                        **{chr(0x09E6 + i): str(i) for i in range(10)},   # Bengali
                        **{chr(0x0BE6 + i): str(i) for i in range(10)},   # Tamil
                        **{chr(0x0C66 + i): str(i) for i in range(10)},   # Telugu
                        **{chr(0x0CE6 + i): str(i) for i in range(10)},   # Kannada
                        **{chr(0x0AE6 + i): str(i) for i in range(10)},   # Gujarati
                        **{chr(0x0A66 + i): str(i) for i in range(10)},   # Gurmukhi (Punjabi)
                        **{chr(0x0660 + i): str(i) for i in range(10)},   # Arabic-Indic
                        **{chr(0x06F0 + i): str(i) for i in range(10)},   # Extended Arabic-Indic (Urdu)
                        **{chr(0x0D66 + i): str(i) for i in range(10)},   # Malayalam
                        **{chr(0x0B66 + i): str(i) for i in range(10)},   # Odia (Assamese shares the Bengali digits)
                        **{chr(0x1C50 + i): str(i) for i in range(10)},   # Ol Chiki (Santali)
                        **{chr(0xABF0 + i): str(i) for i in range(10)}})  # Meitei Mayek (Manipuri)

MONTHS = {
    1: ["january", "jan", "जनवरी", "জানুয়ারি", "জানুয়ারী", "ஜனவரி", "జనవరి", "ಜನವರಿ", "જાન્યુઆરી", "ਜਨਵਰੀ", "جنوری", "ജനുവരി", "ଜାନୁଆରୀ", "ଜାନୁୟାରୀ", "জানুৱাৰী", "جنوري"],
    2: ["february", "feb", "फरवरी", "फ़रवरी", "फेब्रुवारी", "ফেব্রুয়ারি", "ফেব্রুয়ারী", "பிப்ரவரி", "ఫిబ్రవరి", "ಫೆಬ್ರವರಿ", "ફેબ્રુઆરી", "ਫ਼ਰਵਰੀ", "ਫ਼ਰਵਰੀ", "ਫਰਵਰੀ", "فروری", "ഫെബ്രുവരി", "ଫେବୃଆରୀ", "ଫେବୃୟାରୀ", "ফেব্ৰুৱাৰী", "फेब्रुअरी", "فيبروري"],
    3: ["march", "mar", "मार्च", "মার্চ", "மார்ச்", "మార్చి", "ಮಾರ್ಚ್", "માર્ચ", "ਮਾਰਚ", "مارچ", "മാര്‍ച്ച്", "മാർച്ച്", "ମାର୍ଚ୍ଚ", "ମାର୍ଚ", "মাৰ্চ"],
    4: ["april", "apr", "अप्रैल", "एप्रिल", "এপ্রিল", "ஏப்ரல்", "ఏప్రిల్", "ಏಪ್ರಿಲ್", "એપ્રિલ", "ਅਪ੍ਰੈਲ", "ਅਪਰੈਲ", "اپریل", "ഏപ്രില്‍", "ഏപ്രിൽ", "ଏପ୍ରିଲ", "এপ্ৰিল", "अप्रिल", "اپريل"],
    5: ["may", "मई", "मे", "মে", "மே", "మే", "ಮೇ", "મે", "ਮਈ", "مئی", "മേയ്", "മെയ്", "ମେ", "ମଇ", "مئي"],
    6: ["june", "jun", "जून", "জুন", "ஜூன்", "జూన్", "ಜೂನ್", "જૂન", "જુન", "ਜੂਨ", "جون", "ജൂണ്‍", "ജൂൺ", "ଜୁନ", "ଜୁନ୍", "जुन"],
    7: ["july", "jul", "जुलाई", "जुलै", "জুলাই", "ஜூலை", "జూలై", "జులై", "ಜುಲೈ", "જુલાઈ", "જુલાઇ", "ਜੁਲਾਈ", "جولائی", "ജൂലൈ", "ଜୁଲାଇ", "جولاءِ", "جولاء"],
    8: ["august", "aug", "अगस्त", "ऑगस्ट", "আগস্ট", "ஆகஸ்ட்", "ఆగస్టు", "ఆగష్టు", "ಆಗಸ್ಟ್", "ઓગસ્ટ", "ઑગસ્ટ", "ਅਗਸਤ", "اگست", "ഓഗസ്റ്റ്", "ആഗസ്റ്റ്", "ଅଗଷ୍ଟ", "আগষ্ট", "अगस्ट", "آگسٽ"],
    9: ["september", "sep", "sept", "सितंबर", "सितम्बर", "सप्टेंबर", "সেপ্টেম্বর", "செப்டம்பர்", "సెప్టెంబర్", "సెప్టెంబరు", "ಸೆಪ್ಟೆಂಬರ್", "સપ્ટેમ્બર", "ਸਤੰਬਰ", "ستمبر", "സെപ്റ്റംബര്‍", "സെപ്റ്റംബർ", "ସେପ୍ଟେମ୍ବର", "ছেপ্তেম্বৰ", "চেপ্তেম্বৰ", "ছেপ্টেম্বৰ", "सेप्टेम्बर", "سيپٽمبر"],
    10: ["october", "oct", "अक्टूबर", "ऑक्टोबर", "অক্টোবর", "அக்டோபர்", "అక్టోబర్", "అక్టోబరు", "ಅಕ್ಟೋಬರ್", "ઓક્ટોબર", "ઑક્ટોબર", "ਅਕਤੂਬਰ", "اکتوبر", "ഒക്ടോബര്‍", "ഒക്ടോബർ", "ଅକ୍ଟୋବର", "অক্টোবৰ", "अक्टोबर", "آڪٽوبر"],
    11: ["november", "nov", "नवंबर", "नवम्बर", "नोव्हेंबर", "নভেম্বর", "நவம்பர்", "నవంబర్", "నవంబరు", "ನವೆಂಬರ್", "નવેમ્બર", "ਨਵੰਬਰ", "نومبر", "നവംബര്‍", "നവംബർ", "ନଭେମ୍ବର", "নৱেম্বৰ", "নভেম্বৰ", "नोभेम्बर"],
    12: ["december", "dec", "दिसंबर", "दिसम्बर", "डिसेंबर", "ডিসেম্বর", "டிசம்பர்", "డిసెంబర్", "డిసెంబరు", "ಡಿಸೆಂಬರ್", "ડિસેમ્બર", "ਦਸੰਬਰ", "دسمبر", "ഡിസംബര്‍", "ഡിസംബർ", "ଡିସେମ୍ବର", "ডিচেম্বৰ", "ডিসেম্বৰ", "डिसेम्बर", "ڊسمبر"],
}
_MONTH_OF = {name: m for m, names in MONTHS.items() for name in names}
_MONTH_RE = "|".join(sorted((re.escape(n) for n in _MONTH_OF), key=len, reverse=True))
# ordinal endings after the day: English, Gujarati (1લી 2જી 4થી 5મી), Bengali/Assamese (১লা ২রা ৪ঠা ৫ই ২১শে), Hindi/Punjabi
_ORD = r"(?:st|nd|rd|th|મી|લી|જી|થી|ই|শে|লা|রা|ঠা|वीं|वां|वाँ|ਵੀਂ)?"

PATTERNS = [
    ("dmy", re.compile(r"(?<!\d)(\d{1,2})\s*[./-]\s*(\d{1,2})\s*[./-]\s*(\d{4})(?!\d)")),
    ("ymd", re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")),
    ("d_month_y", re.compile(r"(?<!\d)(\d{1,2})" + _ORD + r"(?:\s+of)?[\s,]*(" + _MONTH_RE + r")\.?[\s,]*(\d{4})(?!\d)", re.I)),
    ("month_d_y", re.compile(r"(" + _MONTH_RE + r")\.?\s+(\d{1,2})" + _ORD + r",?\s*(\d{4})(?!\d)", re.I)),
]


HIGH_COURT = ["high court", "हाई कोर्ट", "हाईकोर्ट", "उच्च न्यायालय", "हायकोर्ट", "हाय कोर्ट", "হাইকোর্ট", "হাই কোর্ট",
              "উচ্চ আদালত", "উচ্চ ন্যায়ালয়", "உயர் நீதிமன்ற", "ஹைகோர்ட்", "ஹை கோர்ட்", "హైకోర్టు", "హై కోర్టు", "హైకోర్ట్",
              "ఉన్నత న్యాయస్థాన", "ಹೈಕೋರ್ಟ್", "ಹೈ ಕೋರ್ಟ್", "ಉಚ್ಚ ನ್ಯಾಯಾಲಯ",
              "હાઈકોર્ટ", "હાઇકોર્ટ", "હાઈ કોર્ટ", "હાઇ કોર્ટ", "ઉચ્ચ ન્યાયાલય", "ਹਾਈ ਕੋਰਟ", "ਹਾਈਕੋਰਟ", "ਉੱਚ ਅਦਾਲਤ",
              "ہائی کورٹ", "ہائیکورٹ", "عدالت عالیہ",
              "ഹൈക്കോടതി", "ഹൈ കോടതി", "ହାଇକୋର୍ଟ", "ହାଇ କୋର୍ଟ", "ଉଚ୍ଚ ନ୍ୟାୟାଳୟ", "হাইকোৰ্ট", "হাই কোৰ্ট"]


def names_high_court(text):
    t = (text or "").lower()
    return any(k in t for k in HIGH_COURT)


def account_dates(text):
    """Every calendar date written in the account, as ISO strings."""
    t = (text or "").translate(DIGITS)
    found = set()
    for kind, rx in PATTERNS:
        for m in rx.finditer(t):
            try:
                if kind == "dmy":
                    d = date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
                elif kind == "ymd":
                    d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                elif kind == "d_month_y":
                    d = date(int(m.group(3)), _MONTH_OF[m.group(2).lower()], int(m.group(1)))
                else:
                    d = date(int(m.group(3)), _MONTH_OF[m.group(1).lower()], int(m.group(2)))
                found.add(d.isoformat())
            except (ValueError, KeyError):
                pass
    return found


def case_dates(case):
    """(label, ISO date) for every date in a case file."""
    out = []
    se = case.get("start_event") or {}
    if se.get("date"):
        out.append((f"start event ({se.get('type')})", se["date"]))
    for e in case.get("events") or []:
        if e.get("date"):
            out.append((f"event ({e.get('type')})", e["date"]))
        if e.get("end_date"):
            out.append((f"event end ({e.get('type')})", e["end_date"]))
    if case.get("filing_date"):
        out.append(("filing date", case["filing_date"]))
    if case.get("as_of_date"):
        out.append(("today's date", case["as_of_date"]))
    return out


def _iso(s):
    try:
        return date.fromisoformat(str(s))
    except ValueError:
        return None


def check(case, account):
    problems = []
    if not isinstance(case, dict):
        return {"ok": False, "problems": ["no readable case file"], "account_dates": []}
    written = account_dates(account)
    dates = case_dates(case)
    for label, d in dates:                                            # G1
        if _iso(d) is None:
            problems.append(f"{label}: '{d}' is not a valid date")
        elif d not in written:
            problems.append(f"{label}: {d} does not appear in the client's account")
    parsed = {label: _iso(d) for label, d in dates}
    today = parsed.get("today's date")
    start = next((v for k, v in parsed.items() if k.startswith("start event")), None)
    filing = parsed.get("filing date")
    for label, d in parsed.items():                                   # G2
        if d and today and d > today and label != "today's date":
            problems.append(f"{label} {d} is after today's date {today}")
    if start and filing and filing < start:
        problems.append(f"filing date {filing} is before the start event {start}")
    for label, d in parsed.items():
        if d and start and label.startswith("event (") and d < start:
            problems.append(f"{label} {d} is before the start event {start}")
    art = str(case.get("article", "")).replace(" ", "")              # G4
    if art == "116(a)" and not names_high_court(account):
        problems.append("Article 116(a) is for an appeal to a High Court, but the account does not name the High Court "
                        "(an appeal to any other court gets 30 days under 116(b))")
    if art == "116(b)" and names_high_court(account):
        problems.append("the account names the High Court, so the appeal is under Article 116(a), not 116(b)")
    try:                                                              # G3
        from reckoner import reckon
        rk = reckon(case)
        if rk.status == "invalid":
            problems.extend(rk.reasons)
    except Exception as e:
        problems.append(f"the Reckoner could not read the case file ({type(e).__name__})")
    return {"ok": not problems, "problems": problems, "account_dates": sorted(written)}
