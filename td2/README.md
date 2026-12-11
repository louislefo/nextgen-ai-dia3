# TD 2: Majority Quorum Consensus & Dynamic Model Routing

**Sub-group**: DIA 3 - Group 2  
**Institution**: ESILV - Major Data & Artificial Intelligence (Year 4 / S7)  
**Course**: Next-Generation AI - Trustworthy Generative AI (Didier Parisot)  
**Session Date**: 2026-11-18  
**Pack Version**: `2026-11-18-students-5`  
**Official Assignment**: [TD2 assignment](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td2-en.html)

---

## 1. Overview and Core Objectives

TD 2 moves beyond individual model evaluations to design the two core decision systems of a trustworthy AI architecture:
1. **Majority Voting Consensus ($k$-of-$n$)**: Implementing a strict quorum mechanism across heterogeneous model outputs to detect divergences, filter hallucinations, and safely abstain without fabricating values.
2. **False Consensus Analysis**: Proving empirically and in SQL that consensus among models does not guarantee ground truth, using differential diagnostic queries on `data/boutique.sqlite`.
3. **Dynamic Request Routing**: Formulating an empirical routing policy that directs queries to the lowest-cost capable model and adapting a resource simulator (`atelier-routage.py`) with quotas and deferral rules.

*Operational Constraint*: **No new network batch or API spending is required**. All voting and analysis operate offline using your stored TD 1 traces (`traces-td1.csv`) and database (`data/boutique.sqlite`).

---

## 2. Team Work Breakdown (Three Parallel Pairs)

The session is organized into three parallel operational tracks, followed by an internal cross-review:

```
+---------------------------------------------------------------------------------------+
| 13:30 - 13:45 | Briefing, workspace sync, trace validation                           |
+---------------------------------------------------------------------------------------+
| 13:45 - 15:45 | Parallel Work: Step 1 (Pair A) | Step 2 (Pair B) | Step 3 (Pair C)    |
+---------------------------------------------------------------------------------------+
| 15:45 - 16:00 | Break                                                                 |
+---------------------------------------------------------------------------------------+
| 16:00 - 16:45 | Deliverable Consolidation (Voting Matrix, Delta SQL, Adapted Policy)  |
+---------------------------------------------------------------------------------------+
| 16:45 - 17:15 | Mandatory Internal Cross-Review (Peer walk-through for Moodle Quiz)   |
+---------------------------------------------------------------------------------------+
| 17:15 - 17:30 | Step 4 Plenary Session: Presentation of False Consensus & Routing Rule|
+---------------------------------------------------------------------------------------+
| 17:30 - 17:45 | Table Evaluation by Instructors (Grades Q1, Q2, Q3)                   |
+---------------------------------------------------------------------------------------+
| 17:45 - 18:00 | Individual Moodle Quiz (15 minutes - Mandatory for all members)       |
+---------------------------------------------------------------------------------------+
```

### Pair A: Step 1 - Quorum Voting Engine
* **Engineers**: **Louis Le Forestier**, **Maxime Laurent**
* **Core Tasks**:
  1. [`vote_k_sur_n`](../nextgen_ai/voting.py) implements the quorum contract exposed by `Orchestrateur.vote_k_sur_n` in `skeleton-multi-llm-en.py`.
     - Enforce strict majority constraint: `len(traces_question) // 2 < k <= len(traces_question)` (raise `ValueError` otherwise).
     - Refuse duplicate proposals from identical `(provider, model_requested)` pairs with `ValueError`.
     - Count executed proposals with integer values; unexecuted proposals or errors remain in total $n$ but cast no vote.
     - Return `{"consensus": True, "value": v, "votes": count, "models": [...]}` if a value reaches $k$, otherwise `{"consensus": False, "value": None, "votes": max_votes, "models": []}`.
  2. Validate with synthetic test cases: `python3 td2/atelier-vote.py`.
  3. Build the 20-question comparison matrix comparing the fixed 2-of-3 panel (`gpt-oss-120b`, `north-mini-code:free`, `qwen3.8-27b` with $k=2$) against the 3-of-5 quorum across all TD 1 models.

### Group B: Step 2 - False Consensus Investigation & SQL Delta
* **Engineers**: **Baptiste Noailhac**, **Jean Jaunet**, **Romain Thepaut**
* **Core Tasks**:
  1. Audit TD 1 traces for identical wrong answers (`verdict == "incorrect"` with identical `value`) or inspect historical benchmark case `DEMO-SQL-C11` (where `openai/gpt-oss-20b` and `cohere/north-mini-code:free` both return `0` on C11).
  2. Diagnose faulty SQL clauses in both queries (`c.birth_date = '2001-12-01'` vs contradictory date window).
  3. Author and execute the Delta Diagnostic SQL query on `data/boutique.sqlite` to isolate mismatched customer IDs and order sums, reconciling the exact cent difference against `reference-td1.csv`.
  4. Assess quorum outcome: show whether the false consensus wins 2-of-3, wins 3-of-5, or is suppressed.

### Pair C: Step 3 - Routing Architecture & Simulator Adaptation
* **Engineers**: **Alexandre Jullien Gaildraud**, **Valentin Gourmelon**
* **Core Tasks**:
  1. Calculate empirical TD 1 accuracy rates per question family ($F1$ period, $F2$ age at date, $F2b$ age at order, $F3$ product).
  2. Author 1-page routing policy: dispatch lowest-cost capable model, enforce risk-tiered checking (none only for internal dashboards with 100% TD 1 accuracy, quorum/verification for customer-facing and payouts), and define failover/abstention rules.
  3. Configure the routes and their eligibility in [`routing.py`](routing.py), with portfolio pricing and TD1 evidence.
  4. Analyze queue priority: explain why available subscription allocation is prioritized before deferring for a free quota refill, and define the conditions where this priority should reverse.

---

## 3. Project structure

Each group folder contains its README, two review records and the evidence for its step. The group folders follow the [Moodle project structure](https://learning.devinci.fr/mod/resource/view.php?id=341496).

| Folder | Deliverable | Reviews |
|---|---|---|
| [A-quorum](A-quorum/README.md) | Voting contract and 20-question comparison | [Voting engine](A-quorum/review-1.md), [comparison matrix](A-quorum/review-2.md) |
| [B-consensus](B-consensus/README.md) | Wrong-consensus diagnosis and SQL evidence | [Peer review](B-consensus/review-1.md), [SQL verification](B-consensus/review-2.md) |
| [C-routing](C-routing/README.md) | Routing rule and simulator results | [Policy review](C-routing/review-1.md), [simulator verification](C-routing/review-2.md) |

The three groups use the same [database](data/boutique.sqlite), [traces](traces-td1.csv) and [reference values](reference-td1.csv). The [voting workshop](atelier-vote.py), [routing workshop](atelier-routage.py) and [offline checks](qa/verify-td2.py) run from their existing paths.

---

## 4. Reproduction commands

Run these from the repository root. The [routing policy](routing.py) also runs in TD3.

### 1. Execute Voting Harness on Synthetic Test Cases
```powershell
python3 td2/atelier-vote.py
```
*Expected*: Exercises unanimous consensus, split decision, tie/abstention, and error handling without network access.

### 2. Execute Voting Harness on Real Traces for a Specific Question
```powershell
python3 td2/atelier-vote.py --traces td2/traces-td1.csv --case C02
```

### 3. Run Dynamic Routing Simulator Across Scenarios
```powershell
python3 td2/atelier-routage.py
```

### 4. Run Routing Simulator for a Single Scenario
```powershell
python3 td2/atelier-routage.py --scenario deferrable
```

---

## 5. Deliverables

- [Session plan](PLAN.md) and [TD2 report](../reports/td2.md).
- [Voting tests](A-quorum/voting-tests-en.csv) and the [twenty decisions in the report](../reports/td2.md#23-twenty-question-benchmark-matrix-2-of-3-vs-3-of-5-quorum).
- [Wrong-consensus SQL and diagnostic queries](B-consensus/step2-wrong-consensus.sql).
- [Written routing rule](../reports/td2.md#42-the-rule-one-page) and simulator outputs [before](C-routing/simulator-before.jsonl) and [after](C-routing/simulator-after.jsonl).
