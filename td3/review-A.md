# Cross-review of A's call cost

Cost table draft by Baptiste Noailhac (`264e0e3`). Romain Thepaut prepared
the reproduction on the integration branch. The [plan](PLAN.md#4-cross-review-1445-to-1515)
assigns Alexandre Jullien Gaildraud and Valentin Gourmelon to this review.
Their sign-off is pending.

The [TD1 trace](../td1/traces-td1.csv#L52) for
`groq:openai/gpt-oss-120b:C11`, attempt 1, records 632 input tokens and
419 output tokens. The [price row](day-prices.csv#L2) gives 0.33 and 0.71 USD
per million tokens on 2026-12-02. The cost is
`(632 × 0.33 + 419 × 0.71) / 1,000,000 = 0.00050605 USD`. This matches the
C11 call on line 2 of [the call ledger](cost-calculation-en.csv). Summing
all 20 calls gives 12,814 input and 4,965 output tokens, for 0.00775377 USD
in total and 0.0003876885 USD per question. Real spend remains N/A because
the Groq traces have an empty `cost_native` field and spend evidence is
unavailable. The figures stand as written.

## Sign-off

- **Reviewers:** Valentin Gourmelon, Alexandre Jullien Gaildraud
- **Date:** 2026-12-11
- **Recomputed items:**
  1. Single-call API-equivalent cost on `groq:openai/gpt-oss-120b:C11` (attempt 1, line 52 of `../td1/traces-td1.csv`) using `day-prices.csv` line 2 (`2026-12-02`): `(632 × 0.33 + 419 × 0.71) / 1,000,000 = 0.00050605 USD`.
  2. Full 20-question aggregate for `groq:openai/gpt-oss-120b` (`12,814` input tokens, `4,965` output tokens): `0.00775377 USD` total (`0.0003876885 USD` per question), plus verification that `actual_spend_usd_ex_tax` is `N/A` due to empty `cost_native`.
- **Findings:** All token counts, dated prices, single-call cost, 20-call total, per-question average, and `N/A` real-spend rule match `cost-calculation-en.csv` and the configuration table with zero discrepancy.
- **Fixes applied:** None required; figures validated as written.
