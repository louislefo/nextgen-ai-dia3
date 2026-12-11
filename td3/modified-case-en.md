# TD 3 - Modified case of the day

Friday 11/12/2026, online at 13:30 with the data of the day. You treat this case
in Step 5 of the assignment, in `td3/modified-case.md`. The fact is the same for
all the sub-groups. Each sub-group applies it to its own table.

## The fact that changes

This morning the provider withdrew `openai/gpt-oss-120b`. Every call to this
model is refused before any answer: HTTP 404, no value, no token counter. No
other route serves this exact model. The prices of the day and the other models
do not change.

If your sub-group replaced `openai/gpt-oss-120b` in TD 1, the withdrawn model is
your replacement: the model of line 2 of your table.

## How to apply the fact to your table

No network call is needed: you start again from your traces.

- Each question sent to the withdrawn model becomes one refused call. This call
  stays in `attempts`, it goes into `access_failures`, it has no tokens and it
  costs 0. Its HTTP status is the proof.
- The withdrawn model alone gives no answer on any question.
- A quorum keeps its panel and its threshold: n = 3 and k = 2. The withdrawn
  member stays in n and does not vote. A question has an answer only when the
  two other members return the same value.
- Your routing rule keeps its text. When it sends a question to the withdrawn
  model, apply what your rule says for an unavailable model: next model,
  deferral or abstention. A deferral gives no answer today. If your rule says
  nothing, the question has no answer. When your rule calls a next model, count
  the refused call and the call to the next model.
- A line that never calls the withdrawn model does not change.

## What you write in `td3/modified-case.md`

1. **The new table.** Recompute the six lines of your table with this fact, in a
   second file with the same columns, for example `td3/modified-case-table.csv`.
   Keep your first table as it is at the commit of 15:30.
2. **The new decision.** Keep your use case, your cost of an error and your cost
   of an abstention. Compute the total cost per question of at least three
   configurations of the new table. For a configuration whose cost of calls is
   N/A, write the part of the errors and of the abstentions, and say that the
   total is N/A. Recommend one configuration and name its check.
3. **The difference explained.** For each of the six lines: what changes
   (attempts, access failures, coverage, cost, right answers, wrong answers,
   questions with no answer), or why the line does not change. Then say whether
   your recommendation changes, and how much the withdrawal costs per question
   for your use case: the total cost per question of your new recommendation,
   less the total cost per question of your first recommendation.

## Check before the commit

- [ ] On each line of the new table, right + wrong + no answer = 20, and the cost
      per question is divided by 20.
- [ ] The refused calls are in `attempts` and in `access_failures`, and not in
      `known_usage_attempts`.
- [ ] A line with a model that has no dated price keeps N/A, its coverage and
      its known subtotal.
- [ ] A use case with a customer or a payment keeps a quorum or a deterministic
      check, for the next model of your routing rule too.
- [ ] Each figure of the new decision is read in the new table.
