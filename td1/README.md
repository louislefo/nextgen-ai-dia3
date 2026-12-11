# TD 1: Multi-Model Evaluation & Relational SQL Benchmark

**Sub-group**: DIA 3 - Group 2  
**Institution**: ESILV - Major Data & Artificial Intelligence (Year 4 / S7)  
**Course**: Next-Generation AI - Trustworthy Generative AI (Didier Parisot)  
**Session Date**: 2026-10-21  
**Pack Version**: `2026-10-14-students-1`  
**Official Assignment**: [TD1 assignment](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/enonce-td1-en.html)

---

## 1. Overview and Core Objectives

The primary objective of TD 1 is to establish a rigorous, reproducible baseline comparing **five free, heterogeneous large language models** on a text-to-SQL task against an e-commerce database (`boutique.sqlite`).

Key milestones accomplished:
1. **Deterministic Ground-Truth References (`reference-td1.csv`)**: Formulating and verifying 20 SQL reference queries covering distinct query complexities without calling any LLM.
2. **Provider & Access Verification (`check_access.py`)**: Validating operational status, rate limits, and latency across free endpoints on Groq and OpenRouter.
3. **Structured Inference Execution (`traces-td1.csv`, `traces-td1.jsonl`)**: Running all 20 questions across the 5 models under a strict single-concurrency protocol (100 base calls + retries, totaling 104 trace records).
4. **Failure Taxonomy & Accuracy Analysis (`model-question-comparison-en.csv`)**: Classifying every model output into exact verdict categories (`correct`, `wrong_value`, `sql_rejected`, `access_refused`) and documenting root causes.
5. **Portfolio Positioning (`five-model-summary-en.csv`)**: Mapping model performance across question families and indexing their commercial paid token prices for subsequent routing decisions in TD 2 and TD 3.

---

## 2. Sub-group Work Allocation (7-Member Partition)

To avoid HTTP 429 rate limits on shared IP addresses and ensure cross-verification, work was partitioned across all 7 members:

### Phase 1: Reference SQL Queries (`reference-td1.csv`)
Each member took primary ownership of specific questions with mandatory peer cross-checking on `boutique.sqlite`:

| Member | Assigned Questions | Complexity Category | Cross-Checked By |
|---|---|---|---|
| **Louis Le Forestier** | **C01, C02, C03** | Date intervals (half-open `[start, end)`) | Maxime Laurent |
| **Maxime Laurent** | **C04, C05, C06** | Customer age brackets (exact day/month arithmetic) | Louis Le Forestier |
| **Baptiste Noailhac** | **C07, C08, C09** | Product categories & item filters | Jean Jaunet |
| **Jean Jaunet** | **C10, C11, C12, C13** | Combined multi-table joins & multi-condition filters | Baptiste Noailhac |
| **Alexandre Jullien Gaildraud** | **C14, C15, C16, C17** | Aggregations, order volumes & product join rules | Valentin Gourmelon |
| **Valentin Gourmelon** | **C18, C19, C20** | Complex edge cases, order-date age, multi-month spans | Alexandre Jullien Gaildraud |
| **Romain Thepaut** | **QA & Supervision** | Independent validation of all 20 reference queries | All Members |

*Contract*: All revenue queries compute the total revenue excluding VAT in euro cents (`revenue_cents`) as an integer, defaulting to `0` via `COALESCE(SUM(...), 0)` when no rows match.

### Phase 2: Inference Operators (5 Distinct Models)
Execution was assigned to dedicated operators using personal API keys:

| Operator Role | Assigned Member | Provider Gate | Model Identifier | Architecture / Family | Accuracy | Output Files |
|---|---|---|---|---|---|---|
| **Operator A** | Louis Le Forestier | Groq (Free) | `openai/gpt-oss-120b` | MoE (120B params) | **20/20 (100%)** | `traces-A.csv`, `state-A.jsonl` |
| **Operator B** | Maxime Laurent | Groq (Free) | `openai/gpt-oss-20b` | Dense (20B params) | **18/20 (90%)** | `traces-B.csv`, `state-B.jsonl` |
| **Operator C** | Baptiste Noailhac | OpenRouter (Free) | `cohere/north-mini-code:free` | Code Specialist | **13/20 (65%)** | `traces-C.csv` |
| **Operator D** | Jean Jaunet | Groq (Free) | `qwen/qwen3.8-27b` | Dense (27B params) | **13/20 (65%)** | `traces-D.csv`, `state-D.jsonl` |
| **Operator E** | Alexandre Jullien Gaildraud | OpenRouter (Free) | `dots-studio/dots-3-note-preview:free` | Reasoning Model | **15/20 (75%)** | `traces-E.csv` |
| **Coordinator** | Valentin Gourmelon | Subgroup Hub | Trace auditing, sequential pacing, deduplication | Consolidated `traces-td1.csv` & `.jsonl` |
| **Auditor / QA** | Romain Thepaut | Cross-Review | Secondary verification and report documentation | `reports/td1.md` |

*Operational Rules*:
- Strictly **one ongoing request at a time** across the entire subgroup.
- Minimum **3 seconds pause** between consecutive calls.
- Maximum **1 retry** per failed cell.
- Never hardcode or push API keys to Git.

---

## 3. Evidence and results

- [Reference values and SQL](reference-td1.csv) with [independent reviews](../reviews/README.md).
- [Raw attempts in CSV](traces-td1.csv) and [JSONL](traces-td1.jsonl), including retries and failed calls.
- [Comparison by model and question](model-question-comparison-en.csv), [model summary with prices and family rates](five-model-summary-en.csv), and [prompts as sent](prompts-en.md).
- [TD1 report](../reports/td1.md) and [models × questions pivot](../td3/slides/slides.md#slide-1-the-models-compared). The pivot also includes the TD3 replay.

The 104 attempts cover 100 cells. Using the last attempt per cell, the five models gave 79 correct answers, 17 incorrect answers, and four questions with no answer. The CSV and report give the individual model results and the causes observed in the traces.

The model summary uses the October prices listed in the [course costing method](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/kit-td1/methode-cout-en.html). The TD3 table uses the [December prices](../td3/day-prices.csv).

## 4. Reproduction commands

Run these commands from the repository root with Python 3.10 or later.

```sh
python3 td1/verify-data.py
python3 td1/check_access.py --no-network
python3 td1/skeleton-multi-llm-en.py --rates --state td1/traces-td1.jsonl
python3 td2/qa/verify-td2.py
```

The last command reruns all 20 reference queries and the SQL from the recorded attempts without calling a model. To export a separate replay, choose empty output paths for `--state` and `--out`.

```sh
python3 td1/skeleton-multi-llm-en.py --replay td1/traces-td1.jsonl \
  --state traces-replay.jsonl --out traces-replay.csv
```

The [model runner](../nextgen_ai/orchestrator.py) and [SQLite sandbox](../nextgen_ai/sandbox_sqlite.py) are shared with TD2.
