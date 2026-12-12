## PARISIMA Limitation Reader (Qwen3.5-4B LoRA, 1,390 verified rows)

**What it does.** A client describes an Indian civil dispute in plain words, in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali. This model reads the account and writes a case-file JSON: proceeding, Schedule article, claim, the event that starts time running, events that pause or restart the clock (signed acknowledgments, part payments, a case in the wrong court, certified-copy time, legal disability), filing date, as-of date and missing facts. The PARISIMA Reckoner, a deterministic rule engine for the Limitation Act, 1963, then computes the last day to file and the verdict. The model reads; the engine does the date arithmetic.

**Training data.** 1,390 synthetic cases built structure first. The rule engine generated each case and its label; Qwen3.5-397B (hosted on Adaption) wrote the client's account; every date in every account was checked against the case file. No real people or cases.
We trained on the original verified answers. Adaption's Adaptive Data "enhanced" versions changed or erased the legal article in 34% of rows (Adaption Visualize, 473 of 1,390), so they were not used.

**Training.** Adaption AutoScientist, base Qwen/Qwen3.5-4B, LoRA, instruction tuning, 3 rounds; the best round is published.

**Evaluation.**
- AutoScientist win rate against the base model: **68.6%** (59 wins, 13 losses, 52 ties on 124 held-out rows; ties count as half; judge: Gemini 3.1 Pro).
- Context: on 299 test cases, the best of 9 large hosted models got the exact last day right 58.2% of the time. A head-to-head of this model on the same 299 cases, scored the same way, will be added to this card.

**How to use.** Prompt = the reader instructions + "\n\nClient's account:\n" + the account. Apply the chat template with thinking disabled, decode greedily, then pass the JSON to the Reckoner.

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
tok = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")
base = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3.5-4B", torch_dtype="auto", device_map="auto")
model = PeftModel.from_pretrained(base, "Srija9632/adaption_indian_civil_case_extraction")
```

**Limits.** Covers 16 Schedule articles and sections 3, 4, 6/8, 12, 14, 18 and 19, plus the Supreme Court's COVID-19 exclusion (15.03.2020 to 28.02.2022). Trained on synthetic accounts, so real ones may be messier. A research prototype, not legal advice: a lawyer must confirm any deadline.

Built by Srija Malhar for the Adaptive Intelligence Challenge by Adaption, hosted on HackCulture.
