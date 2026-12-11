# Slide 3 figure sources

Run `python3 td3/build_table.py --check` and `python3 td3/analysis.py` from
the repository root. Line numbers in the table below refer to the
`line` column unless a CSV file line is explicitly stated.

| Figure on [slide 3](slides/slides.md#slide-3-the-recommended-configuration) | Value | Evidence and inputs |
|---|---|---|
| Cost of an error | 200 USD | [Lecture 3](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/lectures/cm3-en.html), “Three use cases, three error costs”, customer figure |
| Cost of an abstention | 2 USD | [Lecture 3](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/lectures/cm3-en.html), same row, last column |
| 120b API equivalent per question | 0.0003876885 USD | [Configuration table](configuration-comparison-en.csv#L3), line 2. Sum the [call ledger](cost-calculation-en.csv) line 2, divide by 20. The [TD1 traces](../td1/traces-td1.csv) total 12,814 input and 4,965 output tokens. Example [C11 attempt 1](../td1/traces-td1.csv#L52). Apply [120b prices](day-prices.csv#L2) dated 2026-12-02. |
| 120b real spend | N/A | [Call ledger](cost-calculation-en.csv), line 2, `actual_spend_usd_ex_tax`. [Spend evidence](actual-spend-evidence.csv#L2), Groq. |
| 120b wrong | 0 of 20 | [Outcomes](outcomes-by-question.csv#L22-L41), line 2, count of cases with `outcome=incorrect`. |
| 120b no answer | 0 of 20 | [Outcomes](outcomes-by-question.csv#L22-L41), line 2, count of cases with `outcome=no answer`. |
| 120b total per question | 0.0003876885 USD | [Analysis script](analysis.py), `total` for line 2. Add 0 error and 0 abstention cost to the API equivalent above. |
| Routing API equivalent per question | 0.0004414525 USD | [Configuration table](configuration-comparison-en.csv#L7), line 6. Sum the [call ledger](cost-calculation-en.csv) line 6, divide by 20. The ledger cites each [TD1 trace](../td1/traces-td1.csv), question, model and attempt. Apply [20b, 120b and Qwen prices](day-prices.csv#L2-L4) dated 2026-12-02. |
| Routing real spend | N/A | [Call ledger](cost-calculation-en.csv), line 6. [Spend evidence](actual-spend-evidence.csv#L2), Groq. |
| Routing wrong | 0 of 20 | [Outcomes](outcomes-by-question.csv#L102-L121), line 6, count of incorrect cases. |
| Routing no answer | 0 of 20 | [Outcomes](outcomes-by-question.csv#L102-L121), line 6, count of cases with no answer. |
| Routing total per question | 0.0004414525 USD | [Analysis script](analysis.py), `total` for line 6. Add 0 error and 0 abstention cost to the API equivalent above. |
| 20b API equivalent per question | 0.000204733 USD | [Configuration table](configuration-comparison-en.csv#L2), line 1. Sum the [call ledger](cost-calculation-en.csv) line 1, divide by 20. The [TD1 traces](../td1/traces-td1.csv) total 12,814 input and 5,323 output tokens. Apply [20b prices](day-prices.csv#L3) dated 2026-12-02. |
| 20b real spend | N/A | [Call ledger](cost-calculation-en.csv), line 1. [Spend evidence](actual-spend-evidence.csv#L2), Groq. |
| 20b wrong | 2 of 20 | [Outcomes](outcomes-by-question.csv#L2-L21), line 1, C02 and C11. [C02 trace](../td1/traces-td1.csv#L124) · [C11 trace](../td1/traces-td1.csv#L170) |
| 20b no answer | 0 of 20 | [Outcomes](outcomes-by-question.csv#L2-L21), line 1, count of cases with no answer. |
| 20b total per question | 20.000204733 USD | [Analysis script](analysis.py), `total` for line 1. Add 2/20 × 200 to 0.000204733. |
| Day quorum API equivalent per question | N/A | [Configuration table](configuration-comparison-en.csv#L6), line 5. The [day model price](day-prices.csv#L7) is unavailable. |
| Day quorum price coverage | 40/60 | [Configuration table](configuration-comparison-en.csv#L6), line 5, `costed_attempts / known_usage_attempts`. See [the call ledger](cost-calculation-en.csv), line 5. |
| Day quorum real spend | N/A | [Call ledger](cost-calculation-en.csv), line 5. [Spend evidence](actual-spend-evidence.csv#L2) explains its Groq calls. |
| Day quorum wrong | 0 of 20 | [Outcomes](outcomes-by-question.csv#L82-L101), line 5, count of incorrect cases. |
| Day quorum no answer | 0 of 20 | [Outcomes](outcomes-by-question.csv#L82-L101), line 5, count of cases with no answer. |
| Day quorum total per question | N/A | [Decision](decision.md#3-total-cost-per-question), line 5. Both outcome costs are zero and the call cost is N/A. |
| 120b input price | 0.33 USD per million | [Price CSV](day-prices.csv#L2), input price, Groq Developer. |
| 120b output price | 0.71 USD per million | [Price CSV](day-prices.csv#L2), output price, Groq Developer. |
| 20b input price | 0.17 USD per million | [Price CSV](day-prices.csv#L3), input price, Groq Developer. |
| 20b output price | 0.36 USD per million | [Price CSV](day-prices.csv#L3), output price, Groq Developer. |
| Price date | 2026-12-02 | [Price CSV](day-prices.csv#L2-L4), `price_date`. |
| Break-even call-cost difference | 0.0001829555 USD per question | [Analysis script](analysis.py), tipping point 1. Subtract the [line 1 cost from line 2](configuration-comparison-en.csv#L2-L3). |
| Error-cost tipping point | 0.001829555 USD per error | [Analysis script](analysis.py), tipping point 1. Divide the preceding difference by 2/20. |
| Qwen output price tipping point | 1.2215 USD per million output tokens | [Analysis script](analysis.py), tipping point 2. Read line 6 ledger cells C03, C12, C13 and C14, the other routes' costs, and the line 2 total. The [Qwen row](day-prices.csv#L4) gives the input price. |
| Qwen output price of the day | 4.00 USD per million output tokens | [Price CSV](day-prices.csv#L4), output price, Groq Developer. |
| Wilson interval | 0 % to 16.1 %, 95 % confidence level | [Analysis script](analysis.py), `wilson(0)` with n = 20 and z = 1.96. Inputs are the [line 2 outcomes](outcomes-by-question.csv#L22-L41). |
| Upper-bound total with unchecked answers | 32.23 USD per question | [Analysis script](analysis.py), upper-bound calculation. Add the line 2 call cost and 0.161130 × 200. |
| Upper-bound total with a complete check | 0.32 USD per question | [Analysis script](analysis.py), upper-bound calculation. Add the line 2 call cost and 0.161130 × 2, assuming all wrong values become abstentions. |
