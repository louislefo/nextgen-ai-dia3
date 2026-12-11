# TD 3, Step 2 (pair B): the outcomes and the decision

Every figure below is read in `td3/configuration-comparison-en.csv` (one line per configuration) or in `td3/outcomes-by-question.csv` (one line per configuration and question). Both are rebuilt by `python td3/build_table.py` from the root of the repository. Every frequency is an observation of this batch of 20 questions.

## 1. The outcomes

**Trace table.** The 20 replayed lines of the day model (`td3/traces-day-model.csv`, `inclusionai/ling-3.0-flash-sante:free`) are added to the 104 real lines of `td1/traces-td1.csv`: `build_table.py` reads the two files as one table of 124 lines. The last attempt of a cell settles its value, as in TD 2.

**Rules.** One model alone: right when the value equals our reference (`td1/reference-td1.csv`), wrong when it is another value, no answer when the model returned no value (HTTP 429, rejected SQL). Quorum: our `vote_k_sur_n` of TD 2 (`td2/skeleton-multi-llm-en.py`) runs on the panel and does not read the reference; the question is right or wrong when a value reaches k votes, and has no answer when the vote abstains. A member with no value stays in n and does not vote.

| Line | Configuration | Right | Wrong | No answer | Questions that are not right |
|---:|---|---:|---:|---:|---|
| 1 | `openai/gpt-oss-20b` alone | 18 of 20 | 2 of 20 | 0 of 20 | wrong: C02 (0), C11 (322160) |
| 2 | `openai/gpt-oss-120b` alone | 20 of 20 | 0 of 20 | 0 of 20 | none |
| 3 | day model alone | 18 of 20 | 2 of 20 | 0 of 20 | wrong: C18 (25290), C19 (0) |
| 4 | 2-of-3 quorum of TD 2 (120b, north-mini-code, qwen) | 16 of 20 | 1 of 20 | 3 of 20 | wrong: C09 (0, voted by north-mini-code and qwen); no answer: C10, C17, C19 |
| 5 | 2-of-3 quorum of the day (120b, 20b, day model) | 20 of 20 | 0 of 20 | 0 of 20 | none |
| 6 | routing rule of TD 2 | 20 of 20 | 0 of 20 | 0 of 20 | none |
| 7 | 3-of-5 quorum of the five TD 1 models (optional) | 17 of 20 | 0 of 20 | 3 of 20 | no answer: C09, C10, C17 |

Line 5, question by question: 16 questions get 3 votes; C02 and C11 get 2 votes (`gpt-oss-20b` is wrong, the two others agree on the reference); C18 and C19 get 2 votes (the day model is wrong, the two others agree on the reference). No question has two members wrong on the same value.

## 2. The use case and its two costs

**Use case: a revenue figure shown to a customer** (customer-facing self-service: a shop reads its own revenue in the assistant).

| Cost | Value | Origin |
|---|---:|---|
| Cost of an error | 200 USD | example value of Lecture 3, slide "Three use cases, three error costs", line "Figure shown to a customer": a complaint, a refund, a customer who doubts the figures |
| Cost of an abstention | 2 USD | example value of the same slide: a person answers by hand |

These two amounts are example values of the lecture. They are not measured in a company: in a real project the business gives them.

## 3. Total cost per question

```
total cost per question = cost of the calls per question
                        + (wrong answers / 20) x 200
                        + (questions with no answer / 20) x 2
```

| Line | Configuration | Calls per question, USD | Wrong | No answer | Errors part, USD | Abstentions part, USD | Total per question, USD |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | `gpt-oss-20b` alone | 0.000204733 | 2 of 20 | 0 of 20 | 20 | 0 | **20.000204733** |
| 2 | `gpt-oss-120b` alone | 0.0003876885 | 0 of 20 | 0 of 20 | 0 | 0 | **0.0003876885** |
| 6 | routing rule of TD 2 | 0.0004414525 | 0 of 20 | 0 of 20 | 0 | 0 | **0.0004414525** |
| 3 | day model alone | N/A | 2 of 20 | 0 of 20 | 20 | 0 | N/A (errors and abstentions: 20) |
| 4 | 2-of-3 quorum of TD 2 | N/A | 1 of 20 | 3 of 20 | 10 | 0.3 | N/A (errors and abstentions: 10.3) |
| 5 | 2-of-3 quorum of the day | N/A | 0 of 20 | 0 of 20 | 0 | 0 | N/A (errors and abstentions: 0) |
| 7 | 3-of-5 quorum of the five TD 1 models | N/A | 0 of 20 | 3 of 20 | 0 | 0.3 | N/A (errors and abstentions: 0.3) |

The three totals of lines 1, 2 and 6 are complete. Lines 3, 4, 5 and 7 each include a model without a dated price for that exact model, so their totals are N/A. For example, the known subtotal of line 5 covers 40 of 60 calls and is 0.01184843 USD for the batch.

## 4. The recommendation

**Recommended configuration: line 2, `openai/gpt-oss-120b` alone, with a deterministic check before the figure is shown.**

- It is the configuration that our figures designate: the lowest complete total, 0.0003876885 USD per question, against 0.0004414525 for the routing rule and 20.000204733 for `gpt-oss-20b` alone.
- **Its check.** A figure shown to a customer does not leave on the word of one model. Before display, the answer is compared with a deterministic reference query run locally (no model call, no token), with the zero-value guard on the questions with an age. On a mismatch the system abstains and a person answers, at 2 USD. This is the check that our routing rule of TD 2 names for the customer use on the age families (`reports/td2.md`, section 4.2); on the period and product-list families that rule names a 2-of-3 quorum, and we replace it here by the same deterministic check, which adds no call. The check does not change the 20 outcomes of line 2 on this batch: the 20 values equal the reference.
- **The fallback.** If `gpt-oss-120b` is unavailable, use the [TD 2 routing rule with the same check](modified-case.md#new-decision-for-a-customer-facing-revenue-figure). In the withdrawal scenario, routing returns 12 correct answers out of 20 and abstains eight times, for an estimated 0.80024492 USD per question. Send the question to a person if routing abstains or the check fails. The day quorum answers 16 correctly in this scenario, with an unknown total cost and replayed responses from a model with no available endpoint.
- **Why not the routing rule (line 6).** Same outcomes, 20 of 20, and 0.000053764 USD more per question: it sends C03, C12, C13 and C14 to `qwen/qwen3.8-27b`, priced 0.80 / 4.00 USD per million. Our rule of TD 2 ordered the models by size when every route was free. It did not read a price.
- **Why not the quorum of the day (line 5).** Same outcomes, 20 of 20, three calls per question instead of one, and a cost that cannot be written: the day model has no paid route. We do not recommend a configuration whose cost is N/A.
- **Why not line 4.** The quorum of TD 2 shows a wrong figure on 1 of 20 (C09) and gives no answer on 3 of 20: 10.3 USD per question before its calls.

**What the recommendation does not say.** Zero wrong answers on 20 questions is not an error rate of zero: the interval and the reading at its upper bound are in `td3/analysis.md`. The deterministic check exists here because the 20 questions have a reference; for a new question in production no reference value exists, and the check becomes an exact query written for the question family plus a sample verified by a person.
