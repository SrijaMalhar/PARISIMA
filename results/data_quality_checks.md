# Duplicates and translation quality

Run 13 Dec 2026. The published training files were read in full from Hugging Face; the translated sets were sampled through the Adaption viewer (the first 500 rows of each, the most the viewer returns).

## Duplicates (published training sets, every row)

| Check | 1,390-row set | 1,927-row set |
|---|---|---|
| Accounts that appear twice | 0 | 0 |
| Identical prompt and answer pairs | 0 | 0 |
| Same account with two different labels | 0 | 0 |
| Rows where a date's year is missing from the account | 0 of 1,390 | 0 of 1,927 |

The 1,927-row set contains all 1,390 rows of the smaller set plus 537 more, so the two are nested, not independent; neither shares an account with the 299 test cases (`decontamination_audit.md`).

## Translation quality (Adaption Expand, Translate)

| Translated set | Rows sampled | Translated rows | Answer still valid JSON | Dates still ISO (YYYY-MM-DD) | Article still a valid Schedule article |
|---|---|---|---|---|---|
| 1,927 verified rows into hi, bn, ta, gu, pa, ur (13,475 rows) | 500 | 400 | 400 | 400 | 400 |
| 1,390 verified rows into hi, bn, mr, ta, te (8,310 rows) | 500 | 410 | 410 | **405** | **405** |
| 1,390 verified rows into gu, pa, ur (5,553 rows) | 500 | 420 | 420 | 420 | 420 |

What the translation changed, and what PARISIMA does about it:

1. **Dates and digits inside the answer, 5 of 410 rows (1.2%) in one set.** Translate rewrote ISO dates in the JSON answer into Bengali digits (for example `২০১৪-০৭-১৭`). The Reckoner cannot read such a date, so these rows are dropped by `tools/verify_invented.py` before any use; the other two sets had none.
2. **The instructions were translated too.** The English reader instructions at the top of each prompt were translated along with the client's account (in 80 to 84% of rows, all the non-original ones). At inference PARISIMA sends English instructions with the account in its own language, so a model trained on these rows sees a slightly different prompt than it will be given. For a clean comparison, translated rows should keep the English instructions and translate only the account.
3. **The `claim` field was translated.** That is a free-text summary, not used by the Reckoner, so it is harmless.
4. **The original-language rows carry an Adaptive Data rewrite.** In the same files, the rows marked `original` have an `enhanced_completion` whose article differs from the verified one in 30 to 50% of the sampled rows (30 of 80, 35 of 90, 50 of 100), the same problem Visualize found on the 1,390-row set. Only `original_completion` is safe to train on.

Translation kept every date in the client's account: in the translated benchmark, 100 of 100 sampled rows kept every date (`bench10_translation_check.md`).
