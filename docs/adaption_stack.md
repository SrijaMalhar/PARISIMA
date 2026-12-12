# PARISIMA as a self-improving Adaption stack

Deployed 12 Dec 2026 as `stack/deepseek-v4-flash-1` on Adaption's self-improving inference.

- **Model:** DeepSeek V4 Flash, the strongest hosted model on PARISIMA-Bench when it only reads and the Reckoner counts (58.2% exact last day on 299 cases, against 47.5% when it computes the date itself).
- **Retrieval:** the verified `indian_civil_case_extraction` rows and their Expand translations. The "Adapted" version is left out because Visualize showed its enhanced completions changed the legal article in 34% of rows.
- **Tools:** Code executor on (used to check that every date in the case file is written in the account, the grounding guard's first test). Web search and memory off, so a client's account is never sent anywhere else or kept between users.
- **Self-improvement:** on. The stack learns from use on quality, latency and token spend.

Call it with the Adaption SDK:

```python
from adaption import Adaption
client = Adaption(api_key="YOUR_API_KEY")
r = client.responses.create(model="stack/deepseek-v4-flash-1", input=READER_INSTRUCTIONS + "\n\nClient's account:\n" + account)
case = json.loads(r.output_text)          # then: guard.check(case, account) and reckoner.reckon(case)
```

The offline 4B stays the recommended path for client data: on the same 49 cases it scored 95.9% exact last day against DeepSeek V4 Flash's 59.2%, and it never leaves the lawyer's machine. The stack is the hosted path for firms that want a managed endpoint that keeps improving.

First test (Hindi account, High Court appeal, case pj00186): the stack returned Article 116(a), the case the offline Q4 model had marked 116(b).
