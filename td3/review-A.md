# Cross-review of A's call cost

Cost table draft by Baptiste Noailhac (`264e0e3`). Romain Thepaut prepared
the reproduction on the integration branch. The [plan](PLAN.md#4-cross-review-1445-to-1515)
assigns Alexandre Jullien Gaildraud and Valentin Gourmelon to this review.
Their sign-off is pending.

The [TD1 trace](../td1/traces-td1.csv#L52) for
`groq:openai/gpt-oss-120b:C11`, attempt 1, records 632 input tokens and
419 output tokens. The [price row](day-prices.csv#L2) gives 0.33 and 0.71 USD
per million tokens on 2026-12-02. The cost is `(632 × 0.33 + 419 × 0.71) / 1,000,000 = 0.00050605 USD`. 
This matches the C11 call on line 2 of [the call ledger](cost-calculation-en.csv).
Summing all 20 calls gives 12,814 input and 4,965 output tokens, for 0.00775377 USD
in total and 0.0003876885 USD per question. Real spend remains N/A because
the Groq traces have an empty `cost_native` field and spend evidence is
unavailable. The figures stand as written.
