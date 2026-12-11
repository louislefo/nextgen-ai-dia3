# Cross-review of B's decision

Decision draft by Baptiste Noailhac (`27f46cc`). Jean Jaunet and Romain Thepaut prepared
the reproduction on the integration branch. The [plan](PLAN.md#4-cross-review-1445-to-1515)
assigns Louis Le Forestier and Maxime Laurent to this review.

The 20b [TD1 traces](../td1/traces-td1.csv) have 12,814 input and 5,323
output tokens. The [20b price row](day-prices.csv#L3) gives 0.17 and 0.36
USD per million. The batch cost is 0.00409466 USD, or 0.000204733 USD per
question. The [outcomes](outcomes-by-question.csv#L2-L21) show errors on
C02 and C11 and zero abstentions. With the [use-case costs](decision.md#2-the-use-case-and-its-two-costs),
the total is `0.000204733 + 2/20 × 200 + 0/20 × 2 = 20.000204733 USD`
per question, matching the decision.

As a quorum spot check, the last TD2 panel values for C09 are 487980, 0
and 0. The output is 0 at k = 2 and the reference is 487980. The day
panel agrees three times on 487980. Both results match the
[per-question export](outcomes-by-question.csv). The figures stand as written.

## Pair A Sign-Off (Maxime Laurent, Louis Le Forestier)

- **Reviewed & signed off by**: Maxime Laurent and Louis Le Forestier (Pair A), 2026-12-11
- **Maxime Laurent**: Verified Line 1 (`20.000204733 USD/q`), Line 2 (`0.0003876885 USD/q`), Line 6 (`0.0004414525 USD/q`, delta vs Line 2 = `+0.000053764 USD/q`), and Line 4 errors+abstentions (`10 + 0.3 = 10.3 USD`, total `N/A`) against `td3/configuration-comparison-en.csv`.
- **Minor finding noted (Maxime Laurent)**: Line 7 (`3-of-5 quorum`, optional) appears in Section 1 (`17/0/3`) of `td3/decision.md` but is omitted from the Section 3 total-cost table (errors+abstentions = `0.3 USD`, total `N/A`). Does not change the recommendation.
- **Louis Le Forestier**: Re-ran `python td3/build_table.py --check` (baseline and `--withdrawn openai/gpt-oss-120b`), `python td3/analysis.py`, and `python td2/qa/verify-td2.py` (16/16 checks passed); spot-checked 3 evidence links in `td3/slide3-sources.md` (`td1/traces-td1.csv#L52`, `td3/day-prices.csv#L2-L4`, `td3/outcomes-by-question.csv#L2-L21`). All figures match.

**Resolution.** The [total-cost table](decision.md#3-total-cost-per-question) now reports line 7 with `0.30 USD` per question for abstentions and an `N/A` total. The recommendation still follows line 2.
