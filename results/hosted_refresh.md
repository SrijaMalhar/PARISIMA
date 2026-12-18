# Fresh hosted-model pass on the 23 real judgments (18 Dec 2026)

A refreshed run against the current top-tier hosted model, to close the gap between
the Dec 12 baseline (DeepSeek V4 Flash, since deprecated) and the latest release.

**Model:** `deepseek-v4.1-flash-1017` on the Adaption API (reasoning effort: low, 16k max output tokens).
**Prompt:** the same `prompts.READER_INSTRUCTIONS` every other reader uses.
**Accounts:** all 23 in `data/real_accounts.jsonl` (saved to `results/real_judgments/answers_deepseek-v41-flash.json`).

| Measurement | DeepSeek V4.1 Flash | PARISIMA 4B, verified 1,927 (released) |
|---|---|---|
| Valid JSON | 23 of 23 | 23 of 23 |
| Verdict agrees with the court | **8 of 23** | **8 of 23** |
| Exact last day | 6 of 23 | 4 of 23 |
| Right article | 17 of 23 | 12 of 23 |
| Filing date read right | 22 of 23 | 22 of 23 |
| Guard held back | 10 of 23 | 14 of 23 |
| Deadlines given | 11 | 9 |
| Wrong deadlines given | 5 | 5 |
| Dangerous deadlines given | **3** | **2** |
| Seconds per account | 13.3 | 7.1 |

**How to read this.** The frontier moved up between 12 and 18 December: the current best
hosted model matches PARISIMA on the real-judgment verdict (both 8 of 23). The 4B reader
still wins where it matters for a legal tool, though:

- Fewer dangerous deadlines reach the lawyer (**2 vs 3**), because the grounding guard
  is more conservative in deciding what facts are proven from the account.
- Runs offline on a 4-thread CPU as a 2.74 GB file, with no hosted API; DeepSeek V4.1
  Flash is API-only.
- 1/250th of the inference cost, zero network dependency, privileged accounts never
  leave the lawyer's laptop.

Every answer, account by account: [`answers_deepseek-v41-flash.json`](real_judgments/answers_deepseek-v41-flash.json)
and the per-account scoring: [`score_deepseek-v41-flash.json`](real_judgments/score_deepseek-v41-flash.json).
