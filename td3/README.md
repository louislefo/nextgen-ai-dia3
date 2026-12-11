# TD 3: quantify and decide

**Sub-group**: DIA 3 - Group 2 · **Session**: 2026-12-11 · **Pack**: `2026-12-11-students-7`
**Assignment**: <https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html>

Every figure of this folder is computed from the traces of the repository and the prices of the day. No network call, no key, Python standard library only.

The SHA-256 digests of the four local inputs match the [official files of the day](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/index.html).

## Rebuild the tables

From the root of the repository, on a fresh clone:

```
python td3/build_table.py
python td3/build_table.py --withdrawn openai/gpt-oss-120b
python td3/analysis.py
```

The first command writes the baseline CSVs. The second writes the three
scenario CSVs with the `modified-case-` prefix. Add `--check` to either
build command to compare the outputs in memory with the files in the
repository. The analysis command reads the baseline tables.

Pre-review snapshot `2e9661f`. Reviewed baseline
`4dc67527a11b8f96b89f8e12974a011093b1366d`.

## Where each file is

| File | Content | Step |
|---|---|---|
| `td3/PLAN.md` | team allocation, milestones and review assignments | session plan |
| `td3/day-prices.csv` | data of the day, as received at 13:30: dated prices of the paid routes, two updated on 2026-12-02 | material |
| `td3/traces-day-model.csv`, `td3/traces-day-model.jsonl` | data of the day, as received: 20 replayed trace lines of `inclusionai/ling-3.0-flash-sante:free` | material |
| `td3/modified-case-en.md` | the modified case of the day, as received | material |
| `td3/build_table.py` | the file that computes the table | 1 |
| `td3/configuration-comparison-en.csv` | **the configuration table**: one line per configuration | 1 |
| `td3/cost-calculation-en.csv` | one line per call of each configuration: tokens, dated price, cost, trace cell | 1 |
| `td3/outcomes-by-question.csv` | one line per configuration and question: value kept, reference, right / wrong / no answer | 1, 2 |
| `td3/actual-spend-evidence.csv` | what proves the real spend when `cost_native` is empty | 1 |
| `td3/decision.md` | outcomes, use case, total cost per question, recommendation and its check | 2 |
| `td3/slides/slides.md` | the three slides | 2 |
| `td3/analysis.md`, `td3/analysis.py` | tipping point, 95 % interval, limits; `python td3/analysis.py` prints every figure | 3 |
| `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` | reproduced checks, findings and review status | 4 |
| `td3/modified-case.md`, `td3/modified-case-*.csv` | withdrawal scenario, revised decision and regenerated evidence | 5 |
| `td3/slide3-sources.md` | trace and calculation links for the third slide | 6 |
| `reports/td3.md` | session report and recorded contributions | hand-in |

The build reads [the 104 TD1 calls](../td1/traces-td1.csv) and [the reference values](../td1/reference-td1.csv). It imports [`vote_k_sur_n`](../nextgen_ai/voting.py) and the [TD2 routing rule](../td2/routing.py) used by the TD2 workshops.

## The table of the day (Step 1, pair A)

Prices of the day, `td3/day-prices.csv`, USD excluding tax per million tokens, source <https://console.groq.com/docs/models>, dated 2026-12-02:

| Model | Paid route | Input | Output | Status |
|---|---|---:|---:|---|
| `openai/gpt-oss-120b` | Groq Developer | 0.33 | 0.71 | updated (kit of 2026-10-05: 0.15 / 0.60) |
| `openai/gpt-oss-20b` | Groq Developer | 0.17 | 0.36 | updated (kit of 2026-10-05: 0.075 / 0.30) |
| `qwen/qwen3.8-27b` | Groq Developer | 0.80 | 4.00 | unchanged |
| `cohere/north-mini-code:free` | none for the exact same model | N/A | N/A | not documented (2026-10-14) |
| `dots-studio/dots-3-note-preview:free` | none for the exact same model | N/A | N/A | not documented (2026-10-14) |
| `inclusionai/ling-3.0-flash-sante:free` (day model) | none: no endpoint serves this model | N/A | N/A | not documented (2026-12-02) |

Extract of `td3/configuration-comparison-en.csv` (the CSV has every column: panel, nature, price date and source, trace files, limitations):

| Line | Configuration | Attempts | Refused | Known usage | Costed | Coverage | Input / output tokens | API equivalent, USD | Known subtotal, USD | API equivalent per question, USD | Real spend, USD | Right / wrong / no answer |
|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|
| 1 | `openai/gpt-oss-20b` alone | 20 | 0 | 20 | 20 | 20/20 | 12,814 / 5,323 | 0.00409466 | not needed | 0.000204733 | N/A | 18 / 2 / 0 |
| 2 | `openai/gpt-oss-120b` alone | 20 | 0 | 20 | 20 | 20/20 | 12,814 / 4,965 | 0.00775377 | not needed | 0.0003876885 | N/A | 20 / 0 / 0 |
| 3 | day model alone (replay) | 20 | 0 | 20 | 0 | 0/20 | 12,958 / 2,527 | N/A | N/A | N/A | 0 | 18 / 2 / 0 |
| 4 | 2-of-3 quorum of TD 2: 120b, north-mini-code, qwen | 64 | 6 | 58 | 38 | 38/58 | 35,356 / 9,952 | N/A | 0.02679617 | N/A | N/A | 16 / 1 / 3 |
| 5 | 2-of-3 quorum of the day: 120b, 20b, day model (real + replay) | 60 | 0 | 60 | 40 | 40/60 | 38,586 / 12,815 | N/A | 0.01184843 | N/A | N/A | 20 / 0 / 0 |
| 6 | routing rule of TD 2 | 20 | 0 | 20 | 20 | 20/20 | 12,768 / 4,848 | 0.00882905 | not needed | 0.0004414525 | N/A | 20 / 0 / 0 |
| 7 | 3-of-5 quorum of the five TD 1 models (optional) | 104 | 6 | 98 | 58 | 58/98 | 60,028 / 20,157 | N/A | 0.03089083 | N/A | N/A | 17 / 0 / 3 |

How to read it:

- **Attempts** count every call: the 4 retries of `qwen/qwen3.8-27b` and each member of a quorum. The 6 refused calls are the HTTP 429 of qwen (C16 twice, C18, C19, C20 twice): they stay in the attempts, they have no token counter and they cost 0.
- **N/A** on lines 3, 4, 5 and 7: one model of the line has no dated price for the exact same model. The known subtotal is the sum of the calls that can be costed. It is not the cost of the configuration and it is not divided by 20.
- **Cost per question** = total / 20 questions asked, on the lines whose total is complete.
- **Real spend** is a separate column, never added to the API equivalent. OpenRouter lines carry `cost_native = 0` in the trace: 0 is a measurement. Groq lines have an empty `cost_native` and the repository holds no dated proof of the plan of the account: the real spend is N/A (`td3/actual-spend-evidence.csv`), it is not 0.
- **Line 3 and line 5**: the 20 lines of the day model are replayed (run of 2026-09-25). They keep their counters and are not a consumption of the day.
- **Line 6**: the rule calls one model per question: `gpt-oss-20b` on 8 questions (F1, F2b, F1+F2b), `qwen3.8-27b` on 4 (F3), `gpt-oss-120b` on 8 (F2 and its combinations). The list is in `td3/outcomes-by-question.csv`, lines with `line = 6`. At the prices of the day the rule costs more per question than `gpt-oss-120b` alone (0.0004414525 against 0.0003876885): it sends the product-list questions to qwen, whose output price is 4.00 USD per million. The rule of TD 2 ordered the models by size because every route was free; it did not read a price.
- No model was replaced in TD 1: lines 1 to 6 use the models of the assignment.
- Every count is an observation of this batch of 20 questions.

## One call computed by hand

Question **C11**, model **`openai/gpt-oss-120b`** (Groq), trace line `td1/traces-td1.csv`, `cell_id = groq:openai/gpt-oss-120b:C11`, attempt 1, HTTP 200.

| Quantity | Value | Where it is read |
|---|---|---|
| Input tokens | 632 | column `tokens_prompt` of the trace line |
| Output tokens | 419 | column `tokens_completion`; the 316 of `tokens_reasoning` are already inside, they are not added |
| Input price | 0.33 USD per million | `td3/day-prices.csv`, Groq Developer, 2026-12-02 |
| Output price | 0.71 USD per million | same line |

```
(632 x 0.33 + 419 x 0.71) / 1,000,000 = (208.56 + 297.49) / 1,000,000 = 0.00050605 USD excluding tax
```

The same call is in `td3/cost-calculation-en.csv` (line 2, C11): `api_equivalent_usd_ex_tax = 0.00050605`. Real spend of this call: N/A (`cost_native` empty, no dated proof of the plan in the repository). At the kit prices of 2026-10-05 the same call gave (632 x 0.15 + 419 x 0.60) / 1,000,000 = 0.0003462 USD: a table prepared with these prices is wrong today.
