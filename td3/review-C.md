# Cross-review of C's break-even calculation

Analysis draft by Baptiste Noailhac (`2dc5511`, `2e9661f`). The
[plan](PLAN.md#4-cross-review-1445-to-1515) assigns Baptiste Noailhac,
Jean Jaunet and Romain Thepaut to this review. Romain Thepaut recorded
the reproduction in `4dc6752`. Group sign-off is pending.

Summing the [TD1 traces](../td1/traces-td1.csv) gives 12,814 input tokens for
each model, 5,323 output tokens for 20b and 4,965 for 120b. Applying
[the dated prices](day-prices.csv#L2-L3) and dividing by 20 gives 0.000204733 and
0.0003876885 USD per question. There are two additional errors with 20b and
zero abstentions in either row. The break-even value is
`(0.0003876885 - 0.000204733) / (2 / 20) = 0.001829555 USD`, in agreement
with [the analysis](analysis.md).

The upper-bound calculation agrees with 32.23 USD at full Wilson precision.
The displayed rate was rounded too early to reproduce the amount. The
[analysis](analysis.md) and its [script](analysis.py) now display six decimals
for this calculation and state the independence assumption.

## Sign-off

### Baptiste Noailhac, 2026-12-11

- **Status:** author of the analysis draft (`2dc5511`, `2e9661f`). This is the author's own re-derivation by hand. It is not an independent review: the independent reproduction is the one Romain Thepaut recorded in `4dc6752`, described above.
- **Recomputed item:** the tipping point on the cost of an error between line 1 (`openai/gpt-oss-20b` alone) and line 2 (`openai/gpt-oss-120b` alone), from the columns of [the configuration table](configuration-comparison-en.csv#L2-L3):
  1. difference of the API-equivalent cost per question: `0.0003876885 - 0.000204733 = 0.0001829555 USD`;
  2. difference of the wrong answers, per question asked: `(2 - 0) / 20 = 0.1`;
  3. tipping point: `0.0001829555 / 0.1 = 0.001829555 USD` per error.
- **Finding:** the three values equal those of [the analysis](analysis.md#2-the-tipping-point). No fix.

Sign-off of Jean Jaunet: pending.
