# TD 3: three slides

DIA 3 - Group 2 · 2026-12-11 · all counts come from one batch of 20 questions. [Reproduction commands](../README.md#rebuild-the-tables)

---

## Slide 1: the models compared

Six models on the same 20 questions: five real runs of TD 1 (2026-10-21) and the day model, replayed (run of 2026-09-25).

R = right, W = wrong, – = no answer. The columns are question IDs C01 to C20.

| Model | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 120b | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R |
| 20b | R | W | R | R | R | R | R | R | R | R | W | R | R | R | R | R | R | R | R | R |
| North | R | W | R | R | R | R | R | W | W | W | W | R | R | R | R | R | W | R | W | R |
| Qwen | R | R | R | R | R | R | R | R | W | W | R | R | R | R | W | – | W | R | W | – |
| Dots | R | R | R | R | R | R | R | R | – | W | R | R | R | R | W | W | – | R | R | R |
| Day model | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | R | W | W | R |

| Model | Right | Wrong | No answer | Questions that are not right | Dated price, USD per million tokens (input / output) |
|---|---:|---:|---:|---|---|
| `openai/gpt-oss-120b` | 20 of 20 | 0 | 0 | none | 0.33 / 0.71, Groq Developer, 2026-12-02 (updated) |
| `openai/gpt-oss-20b` | 18 of 20 | 2 | 0 | C02, C11 | 0.17 / 0.36, Groq Developer, 2026-12-02 (updated) |
| day model `inclusionai/ling-3.0-flash-sante:free` (replay) | 18 of 20 | 2 | 0 | C18, C19 | N/A: no endpoint serves this model |
| `dots-studio/dots-3-note-preview:free` | 15 of 20 | 3 | 2 | wrong C10, C15, C16; no answer C09, C17 | N/A: no paid route of the exact same model |
| `qwen/qwen3.8-27b` | 13 of 20 | 5 | 2 | wrong C09, C10, C15, C17, C19; no answer C16, C20 | 0.80 / 4.00, Groq Developer, 2026-12-02 (unchanged) |
| `cohere/north-mini-code:free` | 13 of 20 | 7 | 0 | C02, C08, C09, C10, C11, C17, C19 | N/A: no paid route of the exact same model |

**The cause of the failures**

- **The age of the customer.** The 10 questions with no age condition (C01, C03 to C07, C12 to C14, C20) are right for the six models, except one HTTP 429. Every wrong answer is on a question with an age.
- **The day model** is right on 7 of the 8 questions with an age on a reference date (C02, C08, C09, C11, C15, C16, C17) and wrong on C19, where its SQL keeps only the customers born exactly 25 years before the reference date and returns 0. It is wrong on C18 (age at the time of the order): its SQL keeps only the orders placed on the birthday itself.
- **No answer** is not a wrong answer: qwen got HTTP 429 on C16 and C20 (limit of 1,000 output tokens per minute), and dots returned an SQL cut at 1,024 output tokens on C09 and C17, rejected before execution.

Sources: `td1/traces-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv`, `td3/outcomes-by-question.csv`.

---

## Slide 2: the quorum and the wrong consensus

| Quorum | Panel | Right | Wrong | No answer | Calls | Cost of the calls |
|---|---|---:|---:|---:|---:|---|
| 2 of 3 of TD 2 (without the day model) | 120b, north-mini-code, qwen | 16 of 20 | 1 of 20 | 3 of 20 | 64 | N/A, coverage 38/58 |
| 2 of 3 of the day (with the day model) | 120b, 20b, day model | 20 of 20 | 0 of 20 | 0 of 20 | 60 | N/A, coverage 40/60 |
| 3 of 5 (optional) | the five TD 1 models | 17 of 20 | 0 of 20 | 3 of 20 | 104 | N/A, coverage 58/98 |

**The wrong consensus: C09.** The quorum of TD 2 kept the value **0** with 2 votes (north-mini-code and qwen); the reference is 487980 and only `gpt-oss-120b` had it. The threshold k = 2 was reached: the vote did not abstain, it published a wrong figure. The two models made the same mistake on the age filter, and an empty filter gives 0.

**The abstentions.** C10, C17 and C19 of the quorum of TD 2: three different values, 1 vote each, no answer. An abstention is not a detected error: on C09 the vote did not abstain and the error went through.

**What would have detected C09.**

- A check against something the models did not produce: the deterministic reference query, or the zero-value guard (a revenue of 0 on a question with an age is recounted).
- A panel that does not share the mistake: with the day panel (120b, 20b, day model) C09 gets 3 votes for 487980. In the 3-of-5 quorum C09 becomes an abstention (2 votes for 0, k = 3).

**With the day model.** The quorum of the day is right on 20 of 20: 16 questions with 3 votes, 4 questions with 2 votes (C02 and C11, where `gpt-oss-20b` is wrong; C18 and C19, where the day model is wrong). Its cost stays N/A: the day model has no dated price.

Sources: `td3/outcomes-by-question.csv` (lines 4, 5, 7), `td3/configuration-comparison-en.csv`, `reports/td2.md` section 3.

---

## Slide 3: the recommended configuration

**Use case: a revenue figure shown to a customer.** Cost of an error: **200 USD**. Cost of an abstention: **2 USD**. Both are example values of Lecture 3, not measured in a company.

**Recommended: `openai/gpt-oss-120b` alone, with a deterministic check before display** (comparison with an exact reference query, zero-value guard; on a mismatch: abstention, a person answers).

| Configuration | API equivalent per question, USD | Real spend, USD | Wrong | No answer | Total cost per question, USD |
|---|---:|---:|---:|---:|---:|
| **`gpt-oss-120b` alone (recommended)** | **0.0003876885** | N/A | 0 of 20 | 0 of 20 | **0.0003876885** |
| routing rule of TD 2 | 0.0004414525 | N/A | 0 of 20 | 0 of 20 | 0.0004414525 |
| `gpt-oss-20b` alone | 0.000204733 | N/A | 2 of 20 | 0 of 20 | 20.000204733 |
| 2-of-3 quorum of the day | N/A (coverage 40/60) | N/A | 0 of 20 | 0 of 20 | N/A |

The two cost columns are never added. Real spend is N/A: `cost_native` is empty on the Groq lines and the repository has no dated proof of the plan.

Prices of 2026-12-02 (Groq Developer): `gpt-oss-120b` 0.33 / 0.71, `gpt-oss-20b` 0.17 / 0.36 USD per million tokens.

**Tipping point.** `gpt-oss-20b` alone and `gpt-oss-120b` alone have the same total cost when an error costs **0.001829555 USD** (2/20 x E = 0.0001829555). Under it, `gpt-oss-20b`; above it, `gpt-oss-120b`. Our use case, at 200 USD per error, is far above. Against the routing rule the wrong answers are equal (0 of 20), so the number that moves is the output price of qwen: the rule becomes cheaper under **1.2215 USD** per million output tokens; the price of the day is 4.00.

**Uncertainty.** For 0 wrong answers out of 20, the 95 % Wilson interval is **0 % to 16.1 %**. At the upper bound, the estimated total is **32.23 USD** per question with unchecked answers, or **0.32 USD** if the check catches every error and sends those questions to a person.

**What this work does not cover.** The 20 questions are not independent and not drawn from real traffic. The reference values exist only on this test bench. The lines of the day model are replayed. Twenty questions give no general error rate, no permanent ranking of the models and no error bound guaranteed by a quorum.

[Sources for each figure](../slide3-sources.md) · [Decision](../decision.md) · [Analysis](../analysis.md)
