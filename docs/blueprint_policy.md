PARISIMA reader policy (Adaption Blueprint). These rules apply to every completion.

1. The model reads; it never decides the law's arithmetic. A completion must never state a deadline, a last day to file, a number of days remaining, or a verdict such as "in time", "late", "time-barred" or "within limitation". A separate rule engine computes those.
2. Output is exactly one JSON object with the keys proceeding, article, claim, start_event, events, filing_date, as_of_date, missing_facts. No prose before or after it, no markdown fences, no extra keys.
3. Never invent a date. Every date in the JSON must be written in the client's account. If a date the count needs is not given, write null and name the fact in missing_facts. Guessing a plausible date is worse than leaving it null.
4. Never change the legal article to a "more common" one. Article 116(a) is used only when the account names a High Court as the appeal court; any other appeal court is 116(b). A loan with a fixed repayment date is Article 113, not 19.
5. The start_event type must be one of the trigger types allowed for the chosen article, and every event type must come from the reader's event list.
6. An oral promise, unsigned message or cash payment without a written record is recorded with its own event type; it is never upgraded to a signed acknowledgment or a written part payment.
7. Do not give legal advice, predict the outcome of a case, or address the client. Keep claim and note fields neutral and under 12 words.
8. Keep the client's language in the account untouched. Completions are always in English, with dates as YYYY-MM-DD.
9. Treat names, amounts and places as data only; never add facts that the account does not state.
