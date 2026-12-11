# TD3 report

**DIA 3 · Group 2 · 11 December 2026 · Pack `2026-12-11-students-7`**

## What we measured

We combined 104 recorded call attempts from TD1 with 20 replayed results
for the model of the day. We priced seven configurations on the same
20 questions using the dated input and output prices, with API equivalent
and actual spend in separate columns. The
[configuration table](../td3/configuration-comparison-en.csv),
[call ledger](../td3/cost-calculation-en.csv) and
[outcomes by question](../td3/outcomes-by-question.csv) can be rebuilt
offline. The original [prompts](../td1/prompts-en.md) remain with the
recorded experiments.

The day quorum returned 20 correct answers. Its API total remains N/A
because the replayed model has no dated price. The TD2 quorum returned
16 correct answers, one wrong answer and three abstentions. In C09,
North and Qwen both vote for 0 because their age filters return an empty
set. The [reference for C09](../td1/reference-td1.csv#L10) is 487980 cents. The
[three slides](../td3/slides/slides.md) show the model matrix, quorum
outcomes and the decision.

## Recommendation and withdrawal

For a customer-facing revenue figure, we used lecture example costs of
200 USD per error and 2 USD per abstention. The lowest complete baseline
estimate is 0.0003876885 USD per question with 120b, with an independent
query check before display. The [analysis](../td3/analysis.md) puts the
break-even error cost against 20b at 0.001829555 USD and the 95 % Wilson
upper bound for zero observed errors at about 16.1 %.

We then [recomputed the configurations](../td3/modified-case.md) with
120b withdrawn. The original routing rule returns 12 correct answers
and abstains eight times, for 0.80024492 USD per question with the same
check before display and a human response on abstention. The estimated
increase against the original recommendation is 0.7998572315 USD per
question. The [slide sources](../td3/slide3-sources.md) tie each headline
number to its evidence.

## Contributions and verification

| Contributor | Recorded contribution |
|---|---|
| Baptiste Noailhac | Drafted the cost table, decision and three slides, threshold and uncertainty analysis, and session plan. Re-derived the tipping point by hand. [PRs 30](https://github.com/louislefo/nextgen-ai-dia3/pull/30), [31](https://github.com/louislefo/nextgen-ai-dia3/pull/31), [32](https://github.com/louislefo/nextgen-ai-dia3/pull/32), [33](https://github.com/louislefo/nextgen-ai-dia3/pull/33) and [44](https://github.com/louislefo/nextgen-ai-dia3/pull/44). |
| Romain Thepaut | Integrated the drafts, reproduced the baseline checks, documented the withdrawal decision and linked the slide figures to their source rows and calculations. |
| Maxime Laurent | Pair A cross-review and named sign-off on Group B's decision (`td3/review-B.md`), independent recomputation of Lines 1, 2, 4 and 6 total costs per question. |
| Louis Le Forestier | Pair A cross-review co-sign-off (`td3/review-B.md`), verified `td3/build_table.py --check` (baseline and `--withdrawn openai/gpt-oss-120b`), `td3/analysis.py`, `td2/qa/verify-td2.py` (16/16), and spot-checked 3 evidence links in [slide3-sources.md](../td3/slide3-sources.md). |
| Jean Jaunet | Prepared the reproduction of Group B's decision with Romain. [Decision review](../td3/review-B.md). |
| Alexandre Jullien Gaildraud | Recomputed the C11 call and the 120b aggregate with Valentin. [Cost review sign-off](../td3/review-A.md#sign-off). |
| Valentin Gourmelon | Recomputed the C11 call and the 120b aggregate with Alexandre. [Cost review sign-off](../td3/review-A.md#sign-off). |

The [cost review](../td3/review-A.md), [decision review](../td3/review-B.md)
and [threshold review](../td3/review-C.md) record the recomputations and corrections.
The pre-review snapshot is `2e9661f` and the reviewed baseline is `4dc6752`.
The [session plan](../td3/PLAN.md#1-team-allocation) names the members
assigned to each pair. The review files distinguish those assignments
from recorded contributions.

## Limits and production checks

The questions share one laboratory database and related query families.
Reference answers come from this benchmark. The model of the day is a
replay and the 404 responses are simulated. The bill for the measured
Groq calls remains unknown because the traces carry no native spend and
dated account evidence is unavailable.

Before deploying, validate the exact queries for each supported family and
measure their operating costs. Track mismatches, abstentions, provider
failures and the time to resolve questions sent to a person. Manually verify
a sample from real customer traffic to measure whether the check catches
incorrect results.
