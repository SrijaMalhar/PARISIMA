This dataset pairs natural accounts of Indian civil disputes with structured JSON case files used to compute limitation deadlines under the Limitation Act, 1963. Each prompt is a realistic first-person or third-person account in plain Indian English, as a client would tell a lawyer or write to a legal-aid clinic. Events are told in the order the person remembers them, dates appear in varied formats, and ordinary detail that does not matter legally is included. The completion is a single JSON object that extracts the proceeding, the Schedule article, the claim, the event that starts time running, events that pause or restart the clock, the filing date, the as-of date and any missing facts. A separate rule engine, not the model, later computes the deadline from this JSON.

### Constraints

#### Prompt constraints
- 120 to 260 words. First person or third person. Plain, natural Indian English, sometimes a little disorganised.
- Fictional Indian people, firms and towns from every region of India. Amounts in rupees. No real people, firms or case names.
- State every date that matters, in varied formats: "5 March 2021", "05/03/2021", "March 5th, 2021", "on the 5th of March 2021". Day, month and year must all be written for every date. Never write a date that is not in the JSON.
- Events in the order a person would remember them, not always in time order.
- Include ordinary detail that does not matter legally (relatives, phone calls, how the parties met).
- Never state a legal conclusion. Never use the words "time-barred", "within limitation", "Article", "Section" or "Limitation Act". Do not give the answer.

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
