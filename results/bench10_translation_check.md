# Do translated accounts keep their dates?

PARISIMA-Bench (299 checked cases, 7 languages) was translated by Adaption Expand into Gujarati, Punjabi and Urdu on 12 Dec 2026, giving 1,196 rows. A translation that changes a single date would change the correct deadline, so before the translated cases are used as a test set their dates are checked against the originals.

Method: every account's dates are read (Western and native digits, English and native month names, native ordinal endings) and the sorted set of dates is used as a key. A translated account whose key equals exactly one original account's key has kept every date, and inherits that case's gold case file and label.

Sample read through the Adaption viewer (its first 100 rows: 33 source rows, 28 Urdu, 22 Punjabi, 17 Gujarati):

| Result | Rows |
|---|---|
| Dates identical to exactly one original case | 99 |
| Dates identical to a group of originals that share the same dates (4 cases) | 1 |
| Dates changed or lost in translation | 0 |

The first run found one Gujarati row unmatched. The cause was not the translation: the account wrote "13મી સપ્ટેમ્બર 2026" (Gujarati "13th"), an ordinal ending the guard did not read. The guard now reads native ordinal endings in Gujarati and Bengali/Assamese (1લી, 5મી, ১লা, ৫ই, ২১শে), with a test; the rerun matched it.

The full 1,196 rows can be matched the same way once the set is exported from Adaption.
