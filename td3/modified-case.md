# TD3 modified case

The [day scenario](modified-case-en.md) withdraws `openai/gpt-oss-120b` from
all routes. Each attempted call returns a simulated HTTP 404 before producing
tokens and costs 0 USD. The original [configuration table](configuration-comparison-en.csv)
and [decision](decision.md) are preserved in baseline commit
`4dc67527a11b8f96b89f8e12974a011093b1366d`.

## Recomputed table

From the repository root, `python3 td3/build_table.py --withdrawn openai/gpt-oss-120b`
generates the [configuration table](modified-case-configuration-comparison-en.csv),
[call ledger](modified-case-cost-calculation-en.csv) and
[outcomes per question](modified-case-outcomes-by-question.csv).

| Line | Configuration | Attempts | Refused | Known usage | Coverage | API USD per question | Right / wrong / no answer |
|---:|---|---:|---:|---:|---|---:|---|
| 1 | 20b alone | 20 | 0 | 20 | 20/20 | 0.000204733 | 18 / 2 / 0 |
| 2 | 120b alone | 20 | 20 | 0 | N/A (0 known) | 0 | 0 / 0 / 20 |
| 3 | Day model alone | 20 | 0 | 20 | 0/20 | N/A | 18 / 2 / 0 |
| 4 | TD2 quorum | 64 | 26 | 38 | 18/38 | N/A | 10 / 1 / 9 |
| 5 | Day quorum | 60 | 20 | 40 | 20/40 | N/A | 16 / 0 / 4 |
| 6 | TD2 routing rule | 20 | 8 | 12 | 12/12 | 0.00024492 | 12 / 0 / 8 |
| 7 | Optional 3-of-5 quorum | 104 | 26 | 78 | 38/78 | N/A | 12 / 0 / 8 |

Coverage divides costed calls by known-usage calls. The known subtotals for
lines 4, 5 and 7 are 0.0190424, 0.00409466 and 0.02313706 USD for the full
batch. Their API totals remain N/A. Each row has 20 outcomes.

## New decision for a customer-facing revenue figure

Keep the same [use case and unit costs](decision.md), 200 USD per wrong
answer and 2 USD per abstention. Total cost per question adds the call cost
to `wrong / 20 × 200` and `no answer / 20 × 2`.

| Line | API USD per question | Error USD per question | Abstention USD per question | Total USD per question |
|---:|---:|---:|---:|---:|
| 1 | 0.000204733 | 2/20 × 200 = 20 | 0 | 20.000204733 |
| 2 | 0 | 0 | 20/20 × 2 = 2 | 2 |
| 3 | N/A | 2/20 × 200 = 20 | 0 | N/A |
| 4 | N/A | 1/20 × 200 = 10 | 9/20 × 2 = 0.9 | N/A |
| 5 | N/A | 0 | 4/20 × 2 = 0.4 | N/A |
| 6 | 0.00024492 | 0 | 8/20 × 2 = 0.8 | **0.80024492** |
| 7 | N/A | 0 | 8/20 × 2 = 0.8 | N/A |

**Recommend line 6 with a deterministic check.** It has the lowest
complete total among the tabulated configurations. Compare each of its
returned values with an independently maintained exact query for that
question family before display. Apply the same check to any alternative
route. If routing abstains, the query is unavailable, or the values
disagree, send the question to a person. All 12 returned values in the
scenario equal the benchmark reference. The check is a deployment
requirement and its operating cost is outside this estimate.

The day quorum has four fewer abstentions on this batch. Its full call
cost is unknown and its third model is a replay, so the evidence supports
the decision on line 6. A separate policy that always runs 20b and checks
every output could turn its two observed errors into abstentions. That
policy would need its own benchmark and a check for each deployed family.

## What changed by configuration

| Line | Effect of the withdrawal |
|---:|---|
| 1 | The 20b calls, cost, coverage and outcomes stay the same because this line never calls 120b. |
| 2 | All 20 attempts become HTTP 404. Known usage and costed calls fall from 20 to 0. The API cost falls from 0.00775377 to 0 USD and the 20 correct answers become 20 abstentions. |
| 3 | The replay calls, unknown API price, coverage and outcomes stay the same because this line never calls 120b. |
| 4 | 20 refusals are added to the 6 recorded access failures at the same 64 attempts. Coverage drops from 38/58 to 18/38 and the known subtotal from 0.02679617 to 0.0190424 USD. The votes diverge on C02, C08, C11, C15, C16 and C20, giving six new abstentions. C09 stays wrong because both remaining models still vote for 0. |
| 5 | 20 of the 60 attempts become refusals. Coverage drops from 40/60 to 20/40 and the known subtotal from 0.01184843 to 0.00409466 USD. The two remaining voters disagree on C02, C11, C18 and C19, giving four abstentions. |
| 6 | Eight first-choice attempts become refusals on C02, C08, C09, C11, C15, C16, C17 and C19. The TD2 rule finds no eligible available route for those families and abstains. The other 12 calls still give correct answers. Coverage changes from 20/20 to 12/12 and the API cost falls from 0.00882905 to 0.0048984 USD for the batch. |
| 7 | 20 refusals are added at the same 104 attempts. Coverage drops from 58/98 to 38/78 and the known subtotal from 0.03089083 to 0.02313706 USD. C02, C11, C15, C16 and C19 lose the third agreeing vote and become abstentions. |
  
The recommendation moves from 120b with a check to routing with a check.
At the assumed costs, the withdrawal adds
`0.80024492 − 0.0003876885 = 0.7998572315 USD` per question. The figure
compares the two recommended configurations on this batch.
