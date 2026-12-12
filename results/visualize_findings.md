# Adaption Visualize findings, 12 Dec 2026 (session 5d1ac291-809e-42fa-9213-4195ee7cce74)

Dataset: indian_civil_case_extraction (1,390 verified rows, adapted by Adaptive Data).

## Article labels: original (verified) vs enhanced (Adaptive Data)
- Original completions: a usable article in all 1,390 rows.
- Of 1,270 rows with usable articles on both sides, 353 (27.8%) changed article; 25.4% of all rows.
- Another 120 rows lost the article (114 null, 6 blank).
- Total rows whose article was changed or lost: 473 of 1,390 (34.0%).
- Invalid values introduced: "116" without (a)/(b) (78 rows), "164" (12), "110" (1), "17" (1).

Most frequent changes (original -> enhanced, rows):
116(b) -> 116 (53); 21 -> 19 (40); 54 -> 55 (32); 14 -> 15 (30); 116(a) -> 116 (25); 113 -> 19 (21); 22 -> 19 (15); 123 -> 164 (12).
Examples also show enhanced "claim" text switched into Telugu/Tamil while the original was English.

## Distributions (enhanced completions)
- Events: at least one event in 558 rows (40.1%); signed acknowledgment 157, unsigned/oral 144, certified copy 72, part payment with record 49, wrong court 45, part payment without record 38, legal disability 37.
- Prompt languages by script: English 545 (39.2%), Devanagari (Hindi/Marathi) 311 (22.4%), Telugu 157, Tamil 137, Kannada 126, Bengali 114.

# Published models (12 Dec 2026)
- Verified 1,390 rows (AutoScientist 18f71f8a, best job 1de5fd10, win rate 0.6855 = 59 wins, 13 losses, 52 ties of 124, ties count half):
  HF https://huggingface.co/Srija9632/adaption_indian_civil_case_extraction
  Kaggle https://www.kaggle.com/models/srijamalhar/adaption_indi-36806449-5877-4204-b51b-3f47031b568e
- Verified 1,927 rows (AutoScientist 743ff8f8, best job ae4d56db, win rate 0.6593 = 83 wins, 25 losses, 74 ties of 182):
  HF https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract
  Kaggle https://www.kaggle.com/models/srijamalhar/adaption_indi-6edc8fe5-4afb-4da4-b7f3-2f0db8abbb3a
