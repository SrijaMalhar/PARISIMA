This dataset pairs accounts of Indian civil disputes, written the way real clients write them in ten Indian languages and in code-mixed speech, with structured JSON case files used to compute limitation deadlines under the Limitation Act, 1963. Each prompt is a realistic account a client would send a lawyer or a legal-aid clinic on WhatsApp, by letter or by email, written natively in its language rather than translated from English. The completion is a single JSON object, always in English, that extracts the proceeding, the Schedule article, the claim, the event that starts time running, events that pause or restart the clock, the filing date, the as-of date and any missing facts. A separate rule engine, not the model, later computes the deadline from this JSON.

### Constraints

#### Language mix of prompts (spread rows across all of these)
- 14% Hinglish: Hindi and English mixed, written in Roman letters, as on WhatsApp ("bhai ne 5 March 2021 ko paise liye the").
- 9% Hindi in Devanagari. 8% each in Tamil, Telugu, Kannada, Marathi, Bengali, Gujarati, Punjabi (Gurmukhi) and Urdu, in their own scripts.
- 8% Tanglish, Kanglish or other code-mixed Roman text with English words for legal and money terms.
- 5% plain Indian English.
- In native-script rows, write some dates with that script's own digits and month names (for example "૧૨ ઓગસ્ટ ૨૦૨૩", "३ मार्च २०२१", "۱۵ جولائی ۲۰۲۴") and some in Western digits.

#### Prompt constraints
- 100 to 240 words. First person or third person. Natural, sometimes disorganised, the way that language is really spoken or texted.
- Fictional Indian people, firms and towns from the region where that language is spoken. Amounts in rupees. No real people, firms or case names.
- State every date that matters, with day, month and year all written. Vary the format. Never write a date that is not in the JSON.
- Events in the order a person would remember them, not always in time order. Include ordinary detail that does not matter legally.
- For appeals, name the court the appeal goes to in that language (for example "हाई कोर्ट", "ਹਾਈ ਕੋਰਟ", "ہائی کورٹ", "district court").
- Never state a legal conclusion and never use words meaning "time-barred", "within limitation", "Article", "Section" or "Limitation Act" in any language. Do not give the answer.

#### Completion constraints
- Output exactly one JSON object and nothing else, with exactly these keys: "proceeding", "article", "claim", "start_event", "events", "filing_date", "as_of_date", "missing_facts".
- "proceeding": "suit", "appeal" or "application".
- "article": a STRING from the list below, for example "15", "113", "116(a)".
- "claim": plain description, at most 12 words.
- "start_event": {"type": trigger type for that article from the list below, "date": "YYYY-MM-DD" or null}.
- "events": list of {"type": event type from the list below, "date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD" or null, "note": at most 12 words}; [] when nothing pauses or restarts the clock.
- "filing_date": "YYYY-MM-DD", or null if nothing has been filed yet. "as_of_date": "YYYY-MM-DD", the date the person is speaking.
- "missing_facts": list of short strings naming any fact the count needs that the account does not give; [] if none. Any date the account does not give is null and named here.
- Every date in the JSON must appear in the account, and every date in the account must appear in the JSON.

#### Articles and their trigger types (spread rows evenly across all of them)
- "14": price of goods sold and delivered, no fixed credit period. Trigger: goods_delivered
- "15": price of goods sold with a fixed credit period. Trigger: credit_period_expired
- "18": price of work done, no time fixed for payment. Trigger: work_done
- "19": money lent with NO date fixed for repayment. Trigger: loan_made
- "21": money lent under an agreement that it is payable on demand. Trigger: loan_made
- "22": money deposited, repayable on demand. Trigger: demand_made
- "52": arrears of rent. Trigger: rent_became_due
- "54": specific performance of a contract, such as an agreement to sell a flat or land. Trigger: date_fixed_for_performance, or refusal_noticed if no date was fixed
- "55": compensation for breach of contract. Trigger: contract_broken
- "59": cancelling or setting aside an instrument such as a sale deed. Trigger: facts_first_known
- "65": possession of immovable property based on title. Trigger: possession_became_adverse
- "113": any other suit with no specific article, including recovery of a loan that had a FIXED repayment date (trigger date = the repayment due date). Trigger: right_to_sue_accrued
- "116(a)": first appeal against a civil court decree to a HIGH COURT; the account must name the High Court. Trigger: decree_date
- "116(b)": first appeal against a civil court decree to a DISTRICT COURT or other court below the High Court; the account must name that court. Trigger: decree_date
- "123": setting aside an ex parte decree. Trigger: decree_date, or knowledge_of_decree if summons was not duly served
- "137": any other application with no specific article. Trigger: right_to_apply_accrued

#### Event types
- acknowledgment_signed: a written letter, signed email or document by the other side admitting the debt or liability. Vary timing: early, within a few weeks before the three-year mark, and after the period has already run out.
- acknowledgment_unsigned_or_oral: a phone call, unsigned WhatsApp message or spoken promise to pay (a realistic distractor).
- part_payment_with_written_record: a payment towards the debt with a receipt or note signed or handwritten by the payer.
- part_payment_without_written_record: a cash payment with nothing in writing from the payer.
- prior_proceeding_wrong_court: the person first went in good faith to a court or forum that could not hear the case; date = when filed there, end_date = when it was returned or dismissed for want of jurisdiction.
- certified_copy_applied: appeals only; date = application for the certified copy of the decree, end_date = when the copy was ready.
- legal_disability: the person was a minor or of unsound mind when the right arose; date = when time would have started, end_date = when the disability ended.

#### Mix across rows
- 35% no events; 20% acknowledgment_signed; 10% acknowledgment_unsigned_or_oral; 10% part_payment_with_written_record; 5% part_payment_without_written_record; 5% prior_proceeding_wrong_court; 5% certified_copy_applied; 10% with at least one missing fact.
- About 15% of rows have key dates between 15 March 2020 and 28 February 2022.
- Dates range from 2012 to 2026; filing dates up to April 2027.
- In about a third of rows, put the filing or as-of date close to a 30-day, 90-day, three-year or twelve-year boundary, on both sides of it.
- Facts must be internally consistent: no payment before the loan, no filing before the events, end_date never before date.
