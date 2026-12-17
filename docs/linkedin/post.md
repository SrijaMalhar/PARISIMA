# LinkedIn post, ready to paste

Attach `assets/parisima_video.mp4` (78 seconds, subtitled, works with the sound off).

---

Every civil case in India has to clear one bar before anyone looks at the merits: the Limitation Act, 1963. File a day late and Section 3 makes the court dismiss the case, even if the other side never objects. For a suit, no court can forgive the delay.

So I built PARISIMA for the Adaptive Intelligence Challenge by Adaption.

A 4B model, trained with Adaption AutoScientist, reads the client's own account in English, Hindi, Marathi, Tamil, Telugu, Kannada or Bengali and writes down the facts. It never does the arithmetic. A deterministic engine counts the days the way the Act does, and a grounding guard refuses to give any deadline unless every date is really in the client's words.

The numbers, on 299 held-out accounts:
→ Untrained Qwen3.5-4B: 0 of 299 exact last days. PARISIMA: 298 of 299.
→ Best of nine large hosted models on the same cases: 58.2%.
→ Offline, 4-bit on a laptop CPU: 95.7%, and of 245 deadlines it gave, 245 were right.
→ The engine agrees with 26 of 26 real Supreme Court and Delhi court verdicts.

Two things I learned that I did not expect.

1. The AI judge was confidently wrong. AutoScientist's own judge preferred the model trained on rewritten data, 89.1% against 68.6%. On the real measure, the exact last day, that model scored 50.2% against 94.3%. Adaption Visualize showed why: the rewrites had changed the legal article in 34% of rows. I released the model the judge liked less.

2. One date is not the answer. The Act gives time only when a condition is met: an acknowledgment restarts the clock if it was written and signed, time in the wrong court is excluded if the case was filed in good faith. A client's account cannot settle any of that. So I made PARISIMA compute every last day the Act allows on the same facts. On the held-out set, 68 of 261 deadlines rest on a condition the other side can contest, and in 19 the outcome itself changes: in time on one reading, barred on another. A lawyer now gets the earliest date that cannot be argued away, and the condition the case turns on.

Open: weights, both training sets, the benchmark with every hosted-model answer, and a browser demo that needs no install.

Demo: https://srijamalhar.github.io/PARISIMA/
Code: https://github.com/SrijaMalhar/PARISIMA
Model: https://huggingface.co/Srija9632/adaption_indian_civil_dispute_extract

#AdaptiveIntelligenceChallenge #Adaption #HackCulture #LegalTech #OpenWeights
