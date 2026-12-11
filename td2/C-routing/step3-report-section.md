## 4. Step 3: Routing rule (Pair C)

**Source:** real TD 1 traces (`td2/traces-td1.csv`, 104 rows, `nature = real`), last attempt per (provider, model, case), giving 100 cells, the same rule as Pairs A and B. Prices come from `td1/portefeuille-modeles-2026-09-28.csv`. Simulator outputs are labelled `nature = simulation`: quota states are scenario inputs, not measurements.
**Evidence:** `td2/atelier-routage.py` (adapted), `td2/C-routing/simulator-before.jsonl`, `td2/C-routing/simulator-after.jsonl`. You can rebuild the rate table with `python3 atelier-routage.py --rates`.

### 4.1 Exact TD 1 rate per family (correct / cases)

| Family | TD 1 cells | gpt-oss-120b (Groq) | gpt-oss-20b (Groq) | qwen3.8-27b (Groq) | north-mini-code:free (OR) | dots-3-note:free (OR) |
|---|---|---|---|---|---|---|
| **F1** period | C01 C04 C05 C06 C07 C20 | **6/6** | **6/6** | 5/6 (C20 HTTP 429) | **6/6** | **6/6** |
| **F2** age at a date | C02 C08 C09 C11 | **4/4** | 2/4 (C02, C11 wrong) | 3/4 (C09 = 0) | 0/4 | 3/4 (C09 `sql_rejected`) |
| **F2b** age at the order | C10 | **1/1** | **1/1** | 0/1 | 0/1 | 0/1 |
| **F3** product list | C03 C12 C13 C14 | **4/4** | **4/4** | **4/4** | **4/4** | **4/4** |
| F1+F2 | C15 | **1/1** | **1/1** | 0/1 | 1/1 | 0/1 |
| F2+F3 | C16 | **1/1** | **1/1** | 0/1 (429) | 1/1 | 0/1 |
| F1+F2+F3 | C17 C19 | **2/2** | **2/2** | 0/2 | 0/2 | 1/2 (C17 rejected) |
| F1+F2b | C18 | **1/1** | **1/1** | 1/1 | 1/1 | 1/1 |
| **Total** | 20 | **20/20** | 18/20 | 13/20 | 13/20 | 15/20 |

**Eligibility rule** (how we read the table):
1. 100 % means correct / **cases**, not correct / executed. A 429 counts as a miss, so qwen is not eligible on F1 (5/6).
2. A combination inherits the failures of its components. north-mini-code is right on C15 and C16, but it scores 0/4 on F2, so we do not trust it on any family that contains an age. With one or two cells per combination, a lucky hit is weaker evidence than four failures on the component.

| Family | Eligible routes (100 % in TD 1) |
|---|---|
| F1 | gpt-oss-20b, north-mini-code, dots, gpt-oss-120b |
| F3 | all five |
| F2b, F1+F2b | gpt-oss-20b, gpt-oss-120b |
| F2, F1+F2, F2+F3, F1+F2+F3 | **gpt-oss-120b only** |

### 4.2 The rule (one page)

All five TD 1 models are **free** routes (portfolio G5, 0 USD), so equal cost is broken by sending the **smallest eligible model first**. This keeps the Groq quota of gpt-oss-120b, the only model at 20/20, for the families where nothing else qualifies. Free order: qwen3.8-27b → gpt-oss-20b → north-mini-code → dots → gpt-oss-120b. Paid fallback: `openai/gpt-oss-120b` on OpenRouter (portfolio G4, 0.15 / 0.60 USD per M tokens, which is **0.000711 USD/request** for a 641 in + 1024 out envelope). It is the same model, but TD 1 measured it on Groq, so this route never runs without a check.

| Family | First model called | If unavailable | Dashboard (internal) | Figure shown to customer | Amount paid out |
|---|---|---|---|---|---|
| F1 | gpt-oss-20b (6/6) | north → dots → 120b → wait for refill / paid 120b → abstain | **none** (6/6) | 2-of-3 quorum of eligible free models | 3-of-5 quorum **and** reference query, human sign-off on mismatch |
| F3 | qwen3.8-27b (4/4) | 20b → north → dots → 120b → … | **none** (4/4) | 2-of-3 quorum (all five at 4/4) | 3-of-5 quorum **and** reference query |
| F2b, F1+F2b | gpt-oss-20b (C10 1/1, C18 1/1) | 120b → wait / paid 120b → abstain | none + zero-value guard | reference query; abstain + review on mismatch | reference query **and** human sign-off |
| F2 and combinations with F2 | gpt-oss-120b (F2 4/4, C15–C17, C19) | wait for Groq refill if it can wait → paid 120b within budget → abstain | none + zero-value guard | reference query; abstain + review on mismatch | reference query **and** human sign-off |
| Unknown family (no TD 1 cell) | none | none | **abstain** | abstain | abstain |

Why the checks are what they are:
- **none** appears only for a low-stakes dashboard on a family where the model scored 100 % in TD 1, as required by the consistency constraint. The "zero-value guard" on age families is a free local check: if the answer is 0, recount rows. Pair B showed that empty filters converge on 0 (C09).
- **Customer, F1/F3:** every model is correct, so a 2-of-3 quorum of free models is cheap and catches a one-off slip.
- **Customer, age families:** a quorum is not enough. On C09 the fixed 2-of-3 panel **published a wrong 0** (north + qwen), and 3-of-5 abstained on C09 and C10, which is safe but gives no answer. Only one model is reliable, so the check must be **deterministic**: the reference SQL template from `reference-td1.csv`, run by the local `script` route (portfolio G5, `retenu`, 0 cost). On mismatch, abstain and send to review.
- **Payout:** reference query plus human sign-off for every family. For F1/F3 we also run a 3-of-5 quorum, since all five free models qualify there.

**Unavailability:** (1) next eligible free model; (2) if `can_wait` and the free route refills before `deadline_minutes`, **defer** and re-measure availability at wake-up (in TD 1, qwen got a 429 on C18/C19 and then succeeded on the second attempt 10–12 s later); (3) otherwise the paid gpt-oss-120b route if `cash <= budget`; (4) otherwise **abstain**: publish no figure. The retained subscription `gpt-5.6-luna#codex` stays **ineligible**: it has no TD 1 cell.

### 4.3 Simulator: before and after adaptation

`python3 atelier-routage.py`. Full JSON lines in `C-routing/simulator-before.jsonl` and `C-routing/simulator-after.jsonl`.

| Scenario | Before (supplied, synthetic resources) | After (our rule; the request becomes a family + a use) |
|---|---|---|
| simple | run `small-free`, reason "eligible included capacity" | F1 dashboard → run **gpt-oss-20b#groq**, check none; reason cites F1 6/6 (C01…C20), excludes qwen F1 5/6 (C20 not_executed) |
| complex | run `senior-subscription` | F2 customer → run **gpt-oss-120b#groq**, reference query; reason: F2 4/4, excludes 20b (C02, C11), qwen (C09), north (0/4), dots (C09 rejected) |
| deferrable | defer `senior-subscription`, wake 60 | 120b Groq exhausted → **defer gpt-oss-120b#groq**, wake 60, recheck at wake-up |
| urgent | run `senior-api`, 0.30 USD | can't wait → run **gpt-oss-120b#openrouter**, 0.000711 USD, reference query |
| budget exhausted | abstain | **abstain**: both 120b routes unavailable or over budget, nothing else at 100 % on F2 |
| high impact | run `senior-subscription`, "source verification and human review" | F2 payout → run gpt-oss-120b#groq, reference query **and** human sign-off |
| unknown capability | abstain (difficulty 4) | family F4 → **abstain**: no TD 1 cell for the family |
| *product for customer* (added) | – | F3 → run qwen3.8-27b#groq, 2-of-3 quorum (qwen, 20b, north) |
| *first model down* (added) | – | F1, 20b down → run **north-mini-code** (next model), no deferral needed |
| *age at order* (added) | – | F2b dashboard → run gpt-oss-20b (C10 1/1), none + zero-value guard |
| *combined payout* (added) | – | F1+F2+F3 → gpt-oss-120b, reason cites C17, C19 and each component |

Changes to the code:
- `RESOURCES` now holds seven portfolio routes with their prices instead of three fictitious ones.
- The integer `level` is replaced by **per-family eligibility recomputed from `traces-td1.csv`**. A single level could not express our data: gpt-oss-20b is 100 % on F2b and on every combination but only 2/4 on F2, so the families are not nested.
- `choose` keeps the supplied branch order: included, then defer, then paid, then abstain. Each `reason` now cites the TD 1 cells of the chosen route and of every excluded route, and `checks` depends on the use and the family.

### 4.4 Priority order in the supplied `choose`

`choose` tests its branches **in sequence and returns at the first non-empty one**. The first branch keeps every eligible, available resource with `cash == 0`, which includes a subscription with `allocation > 0`. The `defer` branch is reached only when that list is empty. So an available subscription always beats waiting for an exhausted free route, even when the free route refills well before `deadline_minutes`. `allocation` only breaks ties among routes that are already available.

Why this order is sound by default:
- **Zero marginal cash:** the subscription is already paid. Using it costs no new money, and an allocation that resets unused is lost anyway ("use it or lose it").
- **Certainty versus a bet:** running now gives the answer now. Deferring is a bet that the quota will be back. The docstring warns that reaching the reset time does not prove capacity is available, so a deferred request can wake up to another 429 and run out of deadline.
- **Fewer moving parts:** no wake-up, no re-check, no second scheduling decision.

When the priority should be **reversed** (defer instead of spending allocation):
- the allocation is **scarce or charged**: the subscription window is nearly used up and will be needed by harder or urgent requests before it resets, or an internal chargeback puts a real price on each allocation unit;
- **and** the request is latency-tolerant (`can_wait`, `deadline_minutes` much larger than `reset_minutes`), for example a nightly dashboard batch;
- **and** the free refill is short and reliable, such as a Groq per-minute token limit (TD 1: qwen C18/C19, a 429 followed by success 10–12 s later).

In these cases, compare `allocation` with the remaining reserve before the first branch: if a free route refills before the deadline, defer.

A further reason applies to our data. The free route has TD 1 evidence, and the subscription (`gpt-5.6-luna#codex`) has none. Our adapted `choose` therefore never picks it, which settles the question by eligibility before cost.

### 4.5 Limitations and notes for TD 3

- 20 questions × 5 models support a **batch-specific hypothesis only**. F2b (C10) and C18 have one cell each, so "100 %" there means 1/1. More age-at-order cells are the first thing to measure.
- The paid gpt-oss-120b route is assumed to behave like the Groq route measured in TD 1, which is why it always carries a check. The provider's quantisation may differ.
- **No free model is enough on its own** for customer or payout figures on F2, F2b and their combinations. Only gpt-oss-120b is reliable there, and C09 shows that a free quorum can agree on a wrong value. These families set the **price of checking** for TD 3: one reference query (≈0 cost) or a human review per figure.
