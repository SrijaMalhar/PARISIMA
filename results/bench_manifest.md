# PARISIMA-Bench, frozen

SHA-256 of every file behind the published numbers. `python tools/bench_manifest.py --check` recomputes them and fails if any file has changed; CI runs it on every push, so a test file cannot change without the check failing in public. To check a download from Hugging Face or Kaggle, run `sha256sum` on it and compare with the table.

| File | What it is | Rows | SHA-256 |
|---|---|---|---|
| `data/test_ids_299.json` | the 299 held-out case ids | 299 | `c9335b4d3bbf3de99d03188c3cf3ceab814307bd3ca427efbcaffc9dac994c85` |
| `data/test_299.jsonl` | the 299 held-out accounts with gold case files | 299 | `70b10dd419f2d34ce3e7443a1bbf40551f240d157469365b6894bc507857f528` |
| `data/test_shifted.jsonl` | the date-shifted metamorphic split | 299 | `93ce8fa4e99b947cf6203c24ba3472654696ba5c38899e4321dcb3e6e9382e68` |
| `data/gold_hard.jsonl` | Hard-set gold case files | 1,500 | `7ad0e59487afa2f847a5a9aa600ae16801811f678e28f4f6964f283e6a3fc205` |
| `data/real_cases_v1.json` | 26 real judgments, the court's facts and verdicts | 26 | `8d6b43e1c5f95de984d0bb34130473c117e117963bdad54209e31dbfc5ab21c4` |
| `data/real_accounts.jsonl` | 23 client accounts written from real judgments | 23 | `56d08fba26b62c2021d1bc93a5e31a8283ece493f2d31ae477ea347312721aa2` |
| `data/out_of_scope_30.jsonl` | 30 disputes beyond the 16 articles | 30 | `b3798cea69e7dc41bc36bce89ca006cc5b0dc004107b64a03738203f7a900a5e` |
| `data/gold_cases_3000.jsonl` | all 3,000 gold case files (test ids are a subset) | 3,000 | `9453da829f2ccbe9242df1cc90dbaa4c1bf5a57395fcd717c4e7354210c68bb8` |
| `release/bench/parisima_bench_299.jsonl` | PARISIMA-Bench as released on Hugging Face and Kaggle | 299 | `70b10dd419f2d34ce3e7443a1bbf40551f240d157469365b6894bc507857f528` |
| `release/bench/parisima_bench_shifted_299.jsonl` | released date-shifted split | 299 | `93ce8fa4e99b947cf6203c24ba3472654696ba5c38899e4321dcb3e6e9382e68` |
| `release/bench/parisima_real_cases_26.json` | released real judgments | 26 | `8d6b43e1c5f95de984d0bb34130473c117e117963bdad54209e31dbfc5ab21c4` |
| `release/bench/real_accounts.jsonl` | released real-judgment accounts | 23 | `56d08fba26b62c2021d1bc93a5e31a8283ece493f2d31ae477ea347312721aa2` |
| `release/bench/hosted_model_answers.jsonl` | every hosted-model answer behind the baseline table | 5,382 | `3a3fab8d02a2c4bfe612a166581472622a3f571d73650921d768647530f2a734` |
