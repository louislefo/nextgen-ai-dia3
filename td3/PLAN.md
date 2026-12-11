# TD 3 Action Plan: Quantify and Decide

**Sub-group**: DIA 3 - Group 2
**Session Date**: 2026-12-11, 13:30 to 18:00
**Pack Version**: `2026-12-11-students-7`
**Assignment**: <https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td3-en.html>
**Files of the day**: <https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/td3-day/index.html>

The files of the day are already in `td3/`, as received: `day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md`. No network call is needed in this session.

---

## 1. Team allocation

Same pairs as TD 2. Change this table first if the sub-group decides otherwise.

| Pair | Members | Step before the break (13:45 to 14:45) | After the break (15:30 to 17:15) | Branch |
|---|---|---|---|---|
| **Pair A** | Louis Le Forestier, Maxime Laurent | **Step 1**: the configuration table, the costs | Step 5: the table again in the modified case | `td3-pair-a` |
| **Group B** | Baptiste Noailhac, Jean Jaunet, Romain Thepaut | **Step 2**: the outcomes, the decision, the three slides | Step 5: the decision again, the difference explained | `td3-pair-b` |
| **Pair C** | Alexandre Jullien Gaildraud, Valentin Gourmelon | **Step 3**: tipping point, uncertainty, limits | Step 6: each figure of slide 3 linked to its evidence | `td3-pair-c` |

Each pair opens one pull request per step. Nobody pushes on `main` directly.

---

## 2. Schedule

| Time | What | Output |
|---|---|---|
| 13:30 to 13:45 | Files of the day read, pairs confirmed | this plan merged |
| 13:45 to 14:45 | Steps 1, 2 and 3 in parallel | first version of the table, of the decision, of the analysis |
| 14:45 to 15:15 | Assembly, three slides, cross-review, fixes | `td3/review-A.md`, `review-B.md`, `review-C.md` |
| **15:30 at the latest** | **Commit of the first table and first decision pushed** | commit hash |
| 15:30 to 16:30 | Step 5: the modified case (`gpt-oss-120b` withdrawn, HTTP 404) | `td3/modified-case.md` and its table |
| 16:30 to 17:15 | Step 6, then check from a fresh clone | `td3/slide3-sources.md` |
| 15:30 to 17:15, once | The oral: 5 to 7 minutes, in English, every member answers, no AI assistant | assessment A, B or C |
| **17:30 at the latest** | **Last commit of the session pushed**, with `reports/td3.md` as it is | commit hash |
| 17:30 to 18:00 | Final quiz on Moodle, individual, 50 questions | quiz mark |
| Sunday 13/12, 23:59 | `reports/td3.md` finished, Moodle entry updated with the commit hash | hand-in |

---

## 3. Work of each pair

### Pair A, Step 1: the configuration table

Deliverables: the table (`td3/configuration-comparison-en.csv`, from `templates/configuration-comparison-en.csv`), the file that computes it, `td3/README.md`.

1. One line per configuration, six at least: `gpt-oss-20b` alone; `gpt-oss-120b` alone; the day model alone; the 2-of-3 quorum of TD 2 (120b, north-mini-code, qwen); the 2-of-3 quorum of the day (120b, 20b, day model); our routing rule of TD 2. Optional: the 3-of-5 quorum.
2. Columns of the assignment: attempts, access failures, known-usage attempts, costed attempts, tokens, API equivalent, known subtotal, cost per question, real spend and its evidence, right / wrong / no answer, price date and source, trace files, limitations.
3. Rules: one call = (input tokens x input price + output tokens x output price) / 1,000,000 at the prices of `td3/day-prices.csv`; output tokens counted once; every retry and every quorum member counted; a refused call (HTTP 429) costs 0; N/A when a price is missing, with coverage and known subtotal; divide by 20 questions asked; real spend in its own column, never added.
4. In `td3/README.md`: where each file is, the command that rebuilds the table from the root of the repository, and one call computed by hand (question, model, tokens, two prices, result).

### Group B, Step 2: the outcomes and the decision

Deliverables: `td3/decision.md`, the three slides in `td3/slides/`.

1. Right / wrong / no answer of each configuration, with the 20 lines of the day model added to the trace table. Quorums run through our `vote_k_sur_n`; the vote does not read the reference.
2. Name one use case. Write the cost of an error and the cost of an abstention, and where they come from.
3. Total cost per question of three configurations at least: calls per question + (wrong / 20) x cost of an error + (no answer / 20) x cost of an abstention. Frequencies written "x of 20".
4. Recommend one configuration and name its check. A customer figure or a payment needs a quorum or a deterministic check, for the fallback model too.
5. Three slides: the models compared; the quorum and the wrong consensus (C09); the recommended configuration.

### Pair C, Step 3: the analysis

Deliverable: `td3/analysis.md`, and its figures on slide 3. Write the formulas first, then put in the figures of pairs A and B.

1. One tipping point between two configurations of our table, with its equation, and the side where our use case stands. If the two configurations have the same number of wrong answers, move another number (a price, a frequency) and say why.
2. The 95 % Wilson interval (n = 20, z = 1.96) of the frequency the decision uses, then the decision read again at the upper bound, with a figure.
3. Three limits at least, among them: the 20 questions are neither independent nor drawn from real traffic; the reference values exist only on this test bench; the lines of the day model are replayed.

---

## 4. Cross-review (14:45 to 15:15)

One commit before the review, one after. Each file names the reviewers, what they recomputed, what they found and what was fixed. A checklist with no finding is not a review.

| File | Reviewers | Recompute |
|---|---|---|
| `td3/review-B.md` | Pair A | one decision of group B (one total cost per question) |
| `td3/review-C.md` | Group B | the tipping point of pair C |
| `td3/review-A.md` | Pair C | one cost line of pair A, from the tokens of the traces |

---

## 5. After the break

- **Pair A**: `td3/modified-case-table.csv`, the six lines again with `gpt-oss-120b` refused (HTTP 404, in attempts and access failures, no token, cost 0). The first table stays as it is at the commit of 15:30.
- **Group B**: `td3/modified-case.md`: new table, new decision (same use case, same two costs), the difference explained line by line, and what the withdrawal costs per question.
- **Pair C**: `td3/slide3-sources.md`: one line per figure of slide 3, with its value and the path of its evidence. A member of another pair follows three links.
- **Everyone**: fresh clone, run the command of `td3/README.md`, check that the table is rebuilt.

---

## 6. Check before each of the two commits

- [ ] Right + wrong + no answer = 20 on every line; cost per question divided by 20.
- [ ] Each price has its date and its source; the two updated prices are those of 2026-12-02.
- [ ] N/A is never replaced by 0; the two cost columns are never added.
- [ ] The routing rule of line 6 is the rule of `td2/atelier-routage.py`.
- [ ] An abstention is not a detected error; the threshold k is not the number of votes obtained.
- [ ] Each conclusion is limited to this batch of 20 questions.
- [ ] No key, token or password in the repository.

## 7. Marking, out of 20

| Element | Points | Owner |
|---|---:|---|
| C1.1 exact table on the data of the day | 4 | Pair A |
| C1.2 decision from the cost of an error and its frequency | 3 | Group B |
| C1.3 three slides, complete repository, three review files | 3 | all |
| C2.1 modified case of the day | 3 | Pair A, Group B |
| C2.2 each figure of slide 3 linked to its evidence | 3 | Pair C |
| C3.1 tipping point | 2 | Pair C |
| C3.2 uncertainty and limits | 2 | Pair C |

The oral then acts on the mark: A unchanged, B minus 3 points, C capped at 9.
