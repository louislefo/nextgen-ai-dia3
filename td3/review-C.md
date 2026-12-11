# Cross-review C of A's call cost

Reviewer names pending confirmation from pair C.

The [TD1 trace](../td1/traces-td1.csv) for
`groq:openai/gpt-oss-120b:C11`, attempt 1, records 632 input tokens and
419 output tokens. The [price row](day-prices.csv) gives 0.33 and 0.71 USD per
million tokens on 2026-12-02. The cost is
`(632 × 0.33 + 419 × 0.71) / 1,000,000 = 0.00050605 USD`. This matches the
C11 call on line 2 of [the call ledger](cost-calculation-en.csv). Real spend
remains N/A for this Groq call because the trace has an empty `cost_native`
field and spend evidence is unavailable. The figures stand as written.
