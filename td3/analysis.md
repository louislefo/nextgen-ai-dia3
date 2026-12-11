# TD 3, Step 3 (pair C): the analysis

Every figure of this file is printed by `python td3/analysis.py`, run from the root of the repository. The script reads `td3/configuration-comparison-en.csv` and `td3/cost-calculation-en.csv`. The use case, the cost of an error (200 USD) and the cost of an abstention (2 USD) are those of `td3/decision.md`.

## 1. The formulas, written before the figures

```
total cost per question = calls per question + (wrong / 20) x E + (no answer / 20) x A

tipping point on E between two configurations X and Y:
    calls_X + wrong_X/20 x E + none_X/20 x A = calls_Y + wrong_Y/20 x E + none_Y/20 x A
    E = [ (calls_Y - calls_X) + (none_Y - none_X)/20 x A ] / [ (wrong_X - wrong_Y)/20 ]

Wilson interval, p observed rate, n = 20, z = 1.96:
    centre     = (p + z*z / (2*n)) / (1 + z*z / n)
    half-width = z * sqrt(p*(1-p)/n + z*z / (4*n*n)) / (1 + z*z / n)
```

## 2. The tipping point

**Configurations.** X is line 1, `openai/gpt-oss-20b` alone. Y is line 2, `openai/gpt-oss-120b` alone, the configuration that `td3/decision.md` recommends. **The number that moves is the cost of an error, E.** An abstention costs 2 USD; the prices of the day and the counts of the table stay fixed.

| Read in the table | Line 1, `gpt-oss-20b` alone | Line 2, `gpt-oss-120b` alone | Difference |
|---|---:|---:|---:|
| Calls per question, USD | 0.000204733 | 0.0003876885 | line 2 costs 0.0001829555 more |
| Wrong answers | 2 of 20 | 0 of 20 | line 2 avoids 2 |
| Questions with no answer | 0 of 20 | 0 of 20 | 0 |

```
Equal total costs:  2 / 20 x E = 0.0001829555 + 0 / 20 x 2
                    E = 0.0001829555 x 20 / 2 = 0.001829555 USD
```

Check: at E = 0.001829555, line 1 costs 0.000204733 + 2/20 x 0.001829555 = 0.0003876885 USD per question, the cost of line 2.

**Reading.** Under 0.0018 USD per error (less than a fifth of a cent), `gpt-oss-20b` alone has the lower total cost. Above, `gpt-oss-120b` alone has the lower total cost. Our use case is a figure shown to a customer, at 200 USD per error: it stands about 109,000 times above the tipping point (200 / 0.001829555), on the side of `gpt-oss-120b`. On this batch, the price difference between the two models never pays for the 2 wrong answers of 20, unless an error costs almost nothing.

### Why not a tipping point on E between line 2 and the routing rule

Line 2 and line 6 have the same number of wrong answers (0 of 20) and of questions with no answer (0 of 20): E disappears from the equation and cannot separate them. Only the price of the calls separates them, so the number that moves is a price: **the output price of `qwen/qwen3.8-27b`**, the model our rule calls on the 4 product-list questions (C03, C12, C13, C14).

```
line 6 = 0.00527385 (its 16 calls to gpt-oss-20b and gpt-oss-120b)
       + (2,509 input tokens x 0.80 + 387 output tokens x P) / 1,000,000
line 2 = 0.00775377

Equal costs:  P = (0.00775377 - 0.00527385 - 0.0020072) x 1,000,000 / 387 = 1.2215 USD per million output tokens
```

Under 1.22 USD per million output tokens for qwen, our routing rule is cheaper than `gpt-oss-120b` alone. Above, `gpt-oss-120b` alone is cheaper. The price of the day is 4.00 USD (Groq Developer, 2026-12-02): the rule stands on the expensive side, which is why `td3/decision.md` does not recommend it.

## 3. The uncertainty

The frequency our decision uses is the frequency of wrong answers of line 2: **0 of 20**.

| Configuration | Wrong answers | Observed rate | 95 % interval (Wilson, n = 20, z = 1.96) |
|---|---:|---:|---|
| Line 2, `gpt-oss-120b` alone | 0 of 20 | 0 % | 0 % to 16.1 % |
| Line 1, `gpt-oss-20b` alone | 2 of 20 | 10 % | 2.8 % to 30.1 % |

**The decision read again at the upper bound, 16.1 %** (0.1611):

- `gpt-oss-120b` alone, **with no check**: 0.0003876885 + 0.1611 x 200 = **32.23 USD per question**. The cost of the calls no longer counts. One model alone is not acceptable for this use case.
- `gpt-oss-120b` alone, **with its deterministic check**: a wrong value stopped by the check becomes an abstention at 2 USD: 0.0003876885 + 0.1611 x 2 = **0.32 USD per question**. This assumes that the check stops every wrong value, which our 20 questions do not measure.

**Does the recommendation hold?** Yes, with its check, and only with it. The observed total, 0.0003876885 USD per question, is the favourable end of a range that goes up to 32.23 USD without the check. The two intervals of the table overlap between 2.8 % and 16.1 %: twenty questions do not prove that `gpt-oss-120b` has a lower error rate than `gpt-oss-20b`. They show 0 against 2 wrong answers on this batch.

## 4. The limits

1. **The 20 questions are not independent and are not drawn from real traffic.** They are written for the lab, on one database and one schema, in a few families; 8 of them carry the same kind of condition, an age on a reference date (C02, C08, C09, C11, C15, C16, C17, C19). The Wilson interval assumes independent draws: the real uncertainty is wider than 0 % to 16.1 %.
2. **The reference values exist only on this test bench.** Right and wrong are known here because our sub-group computed 20 references. For a new question in production no reference exists: the deterministic check of the recommendation has to be written for each question family, and a sample has to be verified by a person.
3. **The lines of the day model are replayed.** Its 20 lines come from a run of 2026-09-25 that we did not make: we did not observe its availability or its latency, and no endpoint serves it today. Lines 3 and 5 are not a consumption of the day.
4. **Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.** One run per model, on one day (2026-10-21), at temperature 0. The quorum of TD 2 published a wrong value on C09 with k reached.
5. **The costs are API equivalents at prices dated 2026-12-02.** Two input prices more than doubled since the kit of 2026-10-05 (`gpt-oss-120b` from 0.15 / 0.60 to 0.33 / 0.71, `gpt-oss-20b` from 0.075 / 0.30 to 0.17 / 0.36). Three models have no dated price and their lines stay N/A. The real spend of the Groq calls is N/A. The totals leave out the cost of writing and running the check and the human time of an abstention beyond the 2 USD example value.
6. **The cost of an error and the cost of an abstention are example values of Lecture 3**, not amounts given by a business.
