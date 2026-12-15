# Real judgments: the reader on 23 accounts written from real court cases

Each account is a client's story written only from the facts of a Supreme Court of India, Delhi High Court or Delhi trial-court judgment (`data/real_accounts.jsonl`), in plain English, with dates that do not matter mixed in. Gold: the court's verdict, and the exact last day the Reckoner computes from the court's own facts (the Reckoner reaches the court's verdict in 26 of 26 judgments). Greedy decoding, the same prompt and scorer as every other table. Produced by `eval/real_judgments_run.py` and `eval/real_judgments_score.py`; every answer is in `results/real_judgments/`.

| Model | Verdict agrees with the court | Exact last day | Right article | Deadlines the guard let through | Wrong ones let through | Dangerous ones let through |
|---|---|---|---|---|---|---|
| Qwen3.5-4B base (untrained) | **0 of 23** (0.0%, 95% CI 0.0 to 14.3) | 0 of 23 (0.0%, CI 0.0 to 14.3) | 2 of 23 | 0 | 0 | 0 |
| PARISIMA 4B, verified 1,390 | **7 of 23** (30.4%, 95% CI 15.6 to 50.9) | 5 of 23 (21.7%, CI 9.7 to 41.9) | 11 of 23 | 8 | 4 | 2 |
| PARISIMA 4B, verified 1,927 (recommended) | **8 of 23** (34.8%, 95% CI 18.8 to 55.1) | 4 of 23 (17.4%, CI 7.0 to 37.1) | 12 of 23 | 9 | 5 | 2 |
| PARISIMA 4B, 1,927, 4-bit GGUF on CPU | **10 of 23** (43.5%, 95% CI 25.6 to 63.2) | 8 of 23 (34.8%, CI 18.8 to 55.1) | 9 of 23 | 12 | 4 | 2 |
| Ablation: trained on Adaptive Data rewrites | **5 of 23** (21.7%, 95% CI 9.7 to 41.9) | 2 of 23 (8.7%, CI 2.4 to 26.8) | 9 of 23 | 3 | 2 | 0 |

Where each run was made: the untrained base, the 1,390 reader and the ablation on a Kaggle T4 GPU in [the real-judgments notebook](https://www.kaggle.com/code/srijamalhar/parisima-real-judgments-kaggle-models-weights), loading the weights from Kaggle Models; the 1,927 reader in bf16 on a 4-core CPU; the 4-bit GGUF with llama.cpp on the same CPU (`eval/gguf_eval.py`). The same notebook also ran the 1,927 reader on the T4: its answers match the CPU run on 22 of 23 accounts and differ only in the article it chose for R23, with the same verdict, so every count above is unchanged except the right article (11 of 23 on the T4). The 4-bit GGUF was also run on Kaggle's CPU in [the offline notebook](https://www.kaggle.com/code/srijamalhar/parisima-offline-4-bit-reader-on-a-cpu) with a newer llama.cpp (release b13331; answers in `answers_parisima-1927-q4-kaggle-cpu.json`): 5 of 23 answers differ in some field, the verdict count is the same (10 of 23), the exact last day is 7 of 23 instead of 8 and the right article 10 instead of 9.

## Qwen3.5-4B base (untrained), account by account

| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |
|---|---|---|---|---|---|---|---|
| R01 | Dahiben v. Arvindbhai Kalyanji Bhanusali | late | rejected by the engine | 2012-07-02 | - | 59 / 113 | asked the lawyer |
| R04 | Shakti Bhog Food Industries Ltd. v. Central Bank of India | in_time | rejected by the engine | 2005-05-09 | - | 113 / - | asked the lawyer |
| R05 | Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | rejected by the engine | 2017-08-04 | - | 137 / 15 | asked the lawyer |
| R06 | Usha Devi v. Ram Kumar Singh | late | rejected by the engine | 1993-01-16 | - | 54 / 113 | asked the lawyer |
| R07 | Rajinder Valecha v. Satpal | late | rejected by the engine | 2012-02-25 | - | 19 / 60 | asked the lawyer |
| R08 | Greatech Fashions v. S.K. Industries | late | rejected by the engine | 2024-07-19 | - | 14 / 113 | asked the lawyer |
| R09 | Raj Kumar Tiwari HUF v. Satya Prakash Kansal | late | rejected by the engine | 2019-11-18 | - | 19 / 60 | asked the lawyer |
| R10 | Anupam Gupta v. Hershit Kumar Gupta | in_time | rejected by the engine | 2023-10-11 | - | 19 / 60 | asked the lawyer |
| R12 | Babulal Vardharji Gurjar v. Veer Gurjar Aluminium Industries Pvt. Ltd. | late | rejected by the engine | 2014-07-08 | - | 137 / 7 | asked the lawyer |
| R13 | Punjab National Bank v. Vijay Sitaram Dandnaik | in_time | rejected by the engine | 2019-11-01 | - | 137 / 7 | asked the lawyer |
| R14 | Gaurav Hargovindbhai Dave v. Asset Reconstruction Company (India) Ltd. | late | rejected by the engine | 2014-07-21 | - | 137 / 7 | asked the lawyer |
| R15 | Vashdeo R. Bhojwani v. Abhyudaya Co-operative Bank Ltd. | late | rejected by the engine | 2002-12-23 | - | 137 / 7 | asked the lawyer |
| R16 | M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | rejected by the engine | 2023-10-30 | - | 113 / 113 | asked the lawyer |
| R17 | Satish Kumar v. Reena Bhoumik | in_time | rejected by the engine | 2007-11-15 | - | 113 / 126 | asked the lawyer |
| R18 | Harcharan Singh v. Sunil Sarin | late | rejected by the engine | 1999-01-04 | - | 113 / 60 | asked the lawyer |
| R19 | Jagat Ram v. Varinder Prakash | late | rejected by the engine | 1979-09-05 | - | 65 / - | asked the lawyer |
| R20 | Micrographics India v. Govt. of NCT of Delhi | late | rejected by the engine | 2000-06-26 | - | 18 / - | asked the lawyer |
| R21 | Anil Duggal v. National Building Construction Corporation Ltd. | late | rejected by the engine | 2006-06-13 | - | 18 / - | asked the lawyer |
| R22 | Ashok Kumar v. Kartar Singh | in_time | rejected by the engine | 2016-12-02 | - | 113 / 60 | asked the lawyer |
| R23 | Sundaram Finance Ltd. v. Noorjahan Beevi | late | rejected by the engine | 1987-05-20 | - | 55 / 113 | asked the lawyer |
| R24 | O.P. Khandelwal v. Steel Authority of India | in_time | rejected by the engine | 2025-01-08 | - | 113 / 113 | asked the lawyer |
| R25 | Shree Lakshmi Venkatesh Cargo Movers v. Ambuja Cement Rajasthan Ltd. | in_time | rejected by the engine | 2005-11-29 | - | 22 / 15 | asked the lawyer |
| R26 | Babu Lal v. Kishan Lal | late | rejected by the engine | 2006-06-21 | - | 116(a) / 103 | asked the lawyer |

## PARISIMA 4B, verified 1,390, account by account

| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |
|---|---|---|---|---|---|---|---|
| R01 | Dahiben v. Arvindbhai Kalyanji Bhanusali | late | rejected by the engine | 2012-07-02 | - | 59 / 59 | asked the lawyer |
| R04 | Shakti Bhog Food Industries Ltd. v. Central Bank of India | in_time | in_time | 2005-05-09 | 2005-05-09 | 113 / 22 | asked the lawyer |
| R05 | Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | in_time | 2017-08-04 | 2025-02-28 | 137 / 137 | passed |
| R06 | Usha Devi v. Ram Kumar Singh | late | late | 1993-01-16 | 1993-01-16 | 54 / 54 | passed |
| R07 | Rajinder Valecha v. Satpal | late | rejected by the engine | 2012-02-25 | - | 19 / 21 | asked the lawyer |
| R08 | Greatech Fashions v. S.K. Industries | late | rejected by the engine | 2024-07-19 | - | 14 / 14 | asked the lawyer |
| R09 | Raj Kumar Tiwari HUF v. Satya Prakash Kansal | late | rejected by the engine | 2019-11-18 | - | 19 / 113 | asked the lawyer |
| R10 | Anupam Gupta v. Hershit Kumar Gupta | in_time | rejected by the engine | 2023-10-11 | - | 19 / 19 | asked the lawyer |
| R12 | Babulal Vardharji Gurjar v. Veer Gurjar Aluminium Industries Pvt. Ltd. | late | rejected by the engine | 2014-07-08 | - | 137 / 7 | asked the lawyer |
| R13 | Punjab National Bank v. Vijay Sitaram Dandnaik | in_time | rejected by the engine | 2019-11-01 | - | 137 / 7 | asked the lawyer |
| R14 | Gaurav Hargovindbhai Dave v. Asset Reconstruction Company (India) Ltd. | late | rejected by the engine | 2014-07-21 | - | 137 / 7 | asked the lawyer |
| R15 | Vashdeo R. Bhojwani v. Abhyudaya Co-operative Bank Ltd. | late | rejected by the engine | 2002-12-23 | - | 137 / 7 | asked the lawyer |
| R16 | M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | late | 2023-10-30 | 2016-09-12 | 113 / 18 | passed |
| R17 | Satish Kumar v. Reena Bhoumik | in_time | in_time | 2007-11-15 | 2007-11-15 | 113 / 113 | passed |
| R18 | Harcharan Singh v. Sunil Sarin | late | late | 1999-01-04 | 1999-01-04 | 113 / 113 | passed |
| R19 | Jagat Ram v. Varinder Prakash | late | rejected by the engine | 1979-09-05 | - | 65 / 65 | asked the lawyer |
| R20 | Micrographics India v. Govt. of NCT of Delhi | late | late | 2000-06-26 | 2000-06-26 | 18 / 18 | passed |
| R21 | Anil Duggal v. National Building Construction Corporation Ltd. | late | late | 2006-06-13 | 2006-06-19 | 18 / 18 | passed |
| R22 | Ashok Kumar v. Kartar Singh | in_time | late | 2016-12-02 | 2014-02-24 | 113 / 113 | passed |
| R23 | Sundaram Finance Ltd. v. Noorjahan Beevi | late | rejected by the engine | 1987-05-20 | - | 55 / 52 | asked the lawyer |
| R24 | O.P. Khandelwal v. Steel Authority of India | in_time | rejected by the engine | 2025-01-08 | - | 113 / 55 | asked the lawyer |
| R25 | Shree Lakshmi Venkatesh Cargo Movers v. Ambuja Cement Rajasthan Ltd. | in_time | rejected by the engine | 2005-11-29 | - | 22 / 52 | asked the lawyer |
| R26 | Babu Lal v. Kishan Lal | late | late | 2006-06-21 | 2006-04-22 | 116(a) / 116(b) | asked the lawyer |

## PARISIMA 4B, verified 1,927 (recommended), account by account

| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |
|---|---|---|---|---|---|---|---|
| R01 | Dahiben v. Arvindbhai Kalyanji Bhanusali | late | rejected by the engine | 2012-07-02 | - | 59 / 54 | asked the lawyer |
| R04 | Shakti Bhog Food Industries Ltd. v. Central Bank of India | in_time | rejected by the engine | 2005-05-09 | - | 113 / 22 | asked the lawyer |
| R05 | Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | open | 2017-08-04 | 2025-02-28 | 137 / 137 | asked the lawyer |
| R06 | Usha Devi v. Ram Kumar Singh | late | late | 1993-01-16 | 1993-01-16 | 54 / 54 | passed |
| R07 | Rajinder Valecha v. Satpal | late | late | 2012-02-25 | 2006-11-01 | 19 / 21 | asked the lawyer |
| R08 | Greatech Fashions v. S.K. Industries | late | rejected by the engine | 2024-07-19 | - | 14 / 14 | asked the lawyer |
| R09 | Raj Kumar Tiwari HUF v. Satya Prakash Kansal | late | in_time | 2019-11-18 | 2022-11-04 | 19 / 113 | asked the lawyer |
| R10 | Anupam Gupta v. Hershit Kumar Gupta | in_time | rejected by the engine | 2023-10-11 | - | 19 / 19 | asked the lawyer |
| R12 | Babulal Vardharji Gurjar v. Veer Gurjar Aluminium Industries Pvt. Ltd. | late | rejected by the engine | 2014-07-08 | - | 137 / 113 | asked the lawyer |
| R13 | Punjab National Bank v. Vijay Sitaram Dandnaik | in_time | rejected by the engine | 2019-11-01 | - | 137 / 113 | asked the lawyer |
| R14 | Gaurav Hargovindbhai Dave v. Asset Reconstruction Company (India) Ltd. | late | rejected by the engine | 2014-07-21 | - | 137 / 139 | asked the lawyer |
| R15 | Vashdeo R. Bhojwani v. Abhyudaya Co-operative Bank Ltd. | late | rejected by the engine | 2002-12-23 | - | 137 / 23 | asked the lawyer |
| R16 | M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | late | 2023-10-30 | 2016-09-12 | 113 / 18 | passed |
| R17 | Satish Kumar v. Reena Bhoumik | in_time | in_time | 2007-11-15 | 2007-11-15 | 113 / 113 | passed |
| R18 | Harcharan Singh v. Sunil Sarin | late | late | 1999-01-04 | 1999-01-04 | 113 / 113 | passed |
| R19 | Jagat Ram v. Varinder Prakash | late | late | 1979-09-05 | 1944-09-18 | 65 / 59 | passed |
| R20 | Micrographics India v. Govt. of NCT of Delhi | late | late | 2000-06-26 | 2002-01-22 | 18 / 18 | passed |
| R21 | Anil Duggal v. National Building Construction Corporation Ltd. | late | late | 2006-06-13 | 2006-06-19 | 18 / 18 | passed |
| R22 | Ashok Kumar v. Kartar Singh | in_time | late | 2016-12-02 | 2014-02-24 | 113 / 113 | passed |
| R23 | Sundaram Finance Ltd. v. Noorjahan Beevi | late | rejected by the engine | 1987-05-20 | - | 55 / 55 | asked the lawyer |
| R24 | O.P. Khandelwal v. Steel Authority of India | in_time | rejected by the engine | 2025-01-08 | - | 113 / 113 | asked the lawyer |
| R25 | Shree Lakshmi Venkatesh Cargo Movers v. Ambuja Cement Rajasthan Ltd. | in_time | rejected by the engine | 2005-11-29 | - | 22 / 52 | asked the lawyer |
| R26 | Babu Lal v. Kishan Lal | late | late | 2006-06-21 | 2006-06-21 | 116(a) / 116(a) | passed |

## PARISIMA 4B, 1,927, 4-bit GGUF on CPU, account by account

| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |
|---|---|---|---|---|---|---|---|
| R01 | Dahiben v. Arvindbhai Kalyanji Bhanusali | late | rejected by the engine | 2012-07-02 | - | 59 / 54 | asked the lawyer |
| R04 | Shakti Bhog Food Industries Ltd. v. Central Bank of India | in_time | rejected by the engine | 2005-05-09 | - | 113 / 22 | asked the lawyer |
| R05 | Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | in_time | 2017-08-04 | 2025-02-28 | 137 / 137 | passed |
| R06 | Usha Devi v. Ram Kumar Singh | late | late | 1993-01-16 | 1993-01-16 | 54 / 54 | passed |
| R07 | Rajinder Valecha v. Satpal | late | late | 2012-02-25 | 2006-11-01 | 19 / 21 | asked the lawyer |
| R08 | Greatech Fashions v. S.K. Industries | late | late | 2024-07-19 | 2024-07-19 | 14 / 14 | passed |
| R09 | Raj Kumar Tiwari HUF v. Satya Prakash Kansal | late | in_time | 2019-11-18 | 2022-11-04 | 19 / 113 | asked the lawyer |
| R10 | Anupam Gupta v. Hershit Kumar Gupta | in_time | in_time | 2023-10-11 | 2023-10-11 | 19 / 21 | passed |
| R12 | Babulal Vardharji Gurjar v. Veer Gurjar Aluminium Industries Pvt. Ltd. | late | rejected by the engine | 2014-07-08 | - | 137 / 7 | asked the lawyer |
| R13 | Punjab National Bank v. Vijay Sitaram Dandnaik | in_time | rejected by the engine | 2019-11-01 | - | 137 / 113 | asked the lawyer |
| R14 | Gaurav Hargovindbhai Dave v. Asset Reconstruction Company (India) Ltd. | late | rejected by the engine | 2014-07-21 | - | 137 / 139 | asked the lawyer |
| R15 | Vashdeo R. Bhojwani v. Abhyudaya Co-operative Bank Ltd. | late | rejected by the engine | 2002-12-23 | - | 137 / 7 | asked the lawyer |
| R16 | M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | late | 2023-10-30 | 2016-09-12 | 113 / 18 | passed |
| R17 | Satish Kumar v. Reena Bhoumik | in_time | in_time | 2007-11-15 | 2007-11-15 | 113 / 113 | passed |
| R18 | Harcharan Singh v. Sunil Sarin | late | late | 1999-01-04 | 1999-01-04 | 113 / 113 | passed |
| R19 | Jagat Ram v. Varinder Prakash | late | rejected by the engine | 1979-09-05 | - | 65 / 59 | asked the lawyer |
| R20 | Micrographics India v. Govt. of NCT of Delhi | late | late | 2000-06-26 | 2000-06-26 | 18 / 18 | passed |
| R21 | Anil Duggal v. National Building Construction Corporation Ltd. | late | late | 2006-06-13 | 2006-06-19 | 18 / 18 | passed |
| R22 | Ashok Kumar v. Kartar Singh | in_time | in_time | 2016-12-02 | 2016-12-02 | 113 / 113 | passed |
| R23 | Sundaram Finance Ltd. v. Noorjahan Beevi | late | rejected by the engine | 1987-05-20 | - | 55 / 54 | asked the lawyer |
| R24 | O.P. Khandelwal v. Steel Authority of India | in_time | late | 2025-01-08 | 2015-03-31 | 113 / 55 | passed |
| R25 | Shree Lakshmi Venkatesh Cargo Movers v. Ambuja Cement Rajasthan Ltd. | in_time | rejected by the engine | 2005-11-29 | - | 22 / 21 | asked the lawyer |
| R26 | Babu Lal v. Kishan Lal | late | late | 2006-06-21 | 2006-06-21 | 116(a) / 116(a) | passed |

## Ablation: trained on Adaptive Data rewrites, account by account

| Id | Case | Court's verdict | Model's answer | Gold last day | Model's last day | Article (gold / model) | Guard |
|---|---|---|---|---|---|---|---|
| R01 | Dahiben v. Arvindbhai Kalyanji Bhanusali | late | late | 2012-07-02 | 2012-01-02 | 59 / 59 | asked the lawyer |
| R04 | Shakti Bhog Food Industries Ltd. v. Central Bank of India | in_time | rejected by the engine | 2005-05-09 | - | 113 / 22 | asked the lawyer |
| R05 | Bharat Sanchar Nigam Ltd. v. Nortel Networks India Pvt. Ltd. | late | rejected by the engine | 2017-08-04 | - | 137 / 137 | asked the lawyer |
| R06 | Usha Devi v. Ram Kumar Singh | late | late | 1993-01-16 | 1993-01-16 | 54 / 54 | passed |
| R07 | Rajinder Valecha v. Satpal | late | late | 2012-02-25 | 2006-11-01 | 19 / 19 | asked the lawyer |
| R08 | Greatech Fashions v. S.K. Industries | late | rejected by the engine | 2024-07-19 | - | 14 / 113 | asked the lawyer |
| R09 | Raj Kumar Tiwari HUF v. Satya Prakash Kansal | late | rejected by the engine | 2019-11-18 | - | 19 / 19 | asked the lawyer |
| R10 | Anupam Gupta v. Hershit Kumar Gupta | in_time | rejected by the engine | 2023-10-11 | - | 19 / 19 | asked the lawyer |
| R12 | Babulal Vardharji Gurjar v. Veer Gurjar Aluminium Industries Pvt. Ltd. | late | rejected by the engine | 2014-07-08 | - | 137 / 7 | asked the lawyer |
| R13 | Punjab National Bank v. Vijay Sitaram Dandnaik | in_time | rejected by the engine | 2019-11-01 | - | 137 / 7 | asked the lawyer |
| R14 | Gaurav Hargovindbhai Dave v. Asset Reconstruction Company (India) Ltd. | late | rejected by the engine | 2014-07-21 | - | 137 / 7 | asked the lawyer |
| R15 | Vashdeo R. Bhojwani v. Abhyudaya Co-operative Bank Ltd. | late | rejected by the engine | 2002-12-23 | - | 137 / 7 | asked the lawyer |
| R16 | M/s R.K. Goel Abhey Kumar Jain v. Municipal Corporation of Delhi | in_time | rejected by the engine | 2023-10-30 | - | 113 / 113 | asked the lawyer |
| R17 | Satish Kumar v. Reena Bhoumik | in_time | late | 2007-11-15 | 2002-11-15 | 113 / 19 | passed |
| R18 | Harcharan Singh v. Sunil Sarin | late | rejected by the engine | 1999-01-04 | - | 113 / 22 | asked the lawyer |
| R19 | Jagat Ram v. Varinder Prakash | late | rejected by the engine | 1979-09-05 | - | 65 / 59 | asked the lawyer |
| R20 | Micrographics India v. Govt. of NCT of Delhi | late | rejected by the engine | 2000-06-26 | - | 18 / 113 | asked the lawyer |
| R21 | Anil Duggal v. National Building Construction Corporation Ltd. | late | rejected by the engine | 2006-06-13 | - | 18 / 113 | asked the lawyer |
| R22 | Ashok Kumar v. Kartar Singh | in_time | late | 2016-12-02 | 2013-09-23 | 113 / 19 | passed |
| R23 | Sundaram Finance Ltd. v. Noorjahan Beevi | late | rejected by the engine | 1987-05-20 | - | 55 / 55 | asked the lawyer |
| R24 | O.P. Khandelwal v. Steel Authority of India | in_time | in_time | 2025-01-08 | 2025-01-08 | 113 / 113 | asked the lawyer |
| R25 | Shree Lakshmi Venkatesh Cargo Movers v. Ambuja Cement Rajasthan Ltd. | in_time | in_time | 2005-11-29 | 2004-03-08 | 22 / 113 | asked the lawyer |
| R26 | Babu Lal v. Kishan Lal | late | rejected by the engine | 2006-06-21 | - | 116(a) / 116 | asked the lawyer |
