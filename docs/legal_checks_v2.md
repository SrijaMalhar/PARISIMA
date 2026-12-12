# Changes for the main Invent run (v2), from legal checks done during the pilot

1. Article 19 covers money lent with NO date fixed for repayment (time runs from the loan).
   Delhi HC (RMS Consultants line) and other HCs: where a loan is repayable on a fixed date,
   time runs from that date, not from the loan, so Article 19 does not fit those facts.
   v2: fixed-date loans -> Article 113, trigger right_to_sue_accrued = the repayment due date.
2. Article 116 has two periods: 90 days for an appeal to a High Court, 30 days to any other court.
   v2: "article" is a string; "116(a)" for High Court appeals, "116(b)" for appeals to a district court;
   the account must say which court the appeal goes to.
3. COVID last day: 90 days from 01.03.2022 = 29.05.2022 (counting 1 March as day one), per the
   SC order of 10.01.2022 as read in practice; the Reckoner uses that.
