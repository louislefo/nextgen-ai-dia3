# Trustworthy Generative AI - DIA 3 - Group 2 

**Institution**: ESILV - Major Data & Artificial Intelligence (Year 4 / S7)  
**Course**: Next-Generation AI - Trustworthy Generative AI (Didier Parisot)  
**Academic Year**: 2026 - 2027  
**Project portal**: [DIA 3 Group 2 results](https://louislefo.github.io/nextgen-ai-dia3/)
**Course hand-in**: [Official requirements and deadlines](https://storage.googleapis.com/docs.g.quanticfactory.io/ESILV/next-generation-ai/latest/students/submission-en.html)

---

## 1. Sub-group Identification

- **Major / Group**: DIA 3 (Data & Artificial Intelligence) - Sub-group 2
- **Team Members (7 members)**:
  1. **Louis Le Forestier** (`louis.le_forestier@edu.devinci.fr`) - Lead Engineer & Consensus System
  2. **Maxime Laurent** (`maxime.laurent@edu.devinci.fr`) - Evaluation & Co-Lead Engineer
  3. **Baptiste Noailhac** (`baptiste.noailhac@edu.devinci.fr`) - SQL Diagnostics & Data Integrity
  4. **Jean Jaunet** (`jean.jaunet@edu.devinci.fr`) - Database Investigation & SQL Modeling
  5. **Alexandre Jullien Gaildraud** (`alexandre.jullien_gaildraud@edu.devinci.fr`) - Routing Policy Architect
  6. **Valentin Gourmelon** (`valentin.gourmelon@edu.devinci.fr`) - Simulator & Concurrency Coordinator
  7. **Romain Thepaut** (`romain.thepaut@edu.devinci.fr`) - SQL Investigation & Evidence Auditor (Group B)

---

## 2. Course Roadmap & Session Index

The module is structured around three sequential laboratory sessions combining empirical benchmark evaluation, consensus engineering, and operational cost optimization:

| Session | Date | Theme & Core Focus | Deliverables & Artifacts | Status |
|---|---|---|---|---|
| **TD 1** | **2026-10-21** | **Compare**: Multi-model evaluation across 5 free heterogeneous LLMs against a deterministic relational SQL benchmark. | [td1/README.md](td1/README.md)<br>[reports/td1.md](reports/td1.md) | **Completed** |
| **TD 2** | **2026-11-18** | **Vote & Route**: $k$-of-$n$ majority voting quorum, false consensus SQL diagnostics, dynamic model routing rules. | [td2/README.md](td2/README.md)<br>[td2/PLAN.md](td2/PLAN.md)<br>[reports/td2.md](reports/td2.md) | **Completed** |
| **TD 3** | **2026-12-11** | **Quantify & Decide**: Configuration costing, customer use case, three-slide pitch and withdrawal scenario. | [td3/README.md](td3/README.md)<br>[reports/td3.md](reports/td3.md) | **Pack `2026-12-11-students-7`** |

---

## 3. Repository architecture

| Location | Responsibility |
|---|---|
| [`nextgen_ai/`](nextgen_ai/) | Shared model runner, access checks, read-only SQL execution, and quorum vote |
| [`td1/`](td1/) | Benchmark inputs, reference SQL, prompts, and recorded attempts |
| [`td2/`](td2/) | [Quorum, wrong consensus and routing](td2/README.md#3-project-structure), each with its evidence and reviews |
| [`td3/`](td3/) | Cost and outcome tables, withdrawal scenario, decision, analysis, and slides |
| [`reports/`](reports/) | Session reports linked to the evidence for each TD |
| [`website/`](website/) | GitHub Pages summary |

The TD1 and TD2 scripts keep the filenames from the course kit. They run the shared implementation with their own workspace's data and configuration. TD2 and TD3 use the same quorum vote and routing rule.

From the repository root, reproduce the checks with Python 3.10 or later.

```sh
python3 td1/verify-data.py
python3 td2/qa/verify-td2.py
python3 td3/build_table.py --check
python3 td3/build_table.py --withdrawn openai/gpt-oss-120b --check
python3 td3/analysis.py
```

The course asks for the public repository URL, the full commit hash, and a link to the report at that commit in the same Moodle entry. Keep the entries for all three TDs. [Moodle hand-in](https://learning.devinci.fr/mod/assign/view.php?id=334283).

---

## 4. Environment & Prerequisites

- **Python**: `>= 3.10` (tested on Python 3.11.9, SQLite 3.45.1)
- **Dependencies**: Python standard library for offline checks. The provider access probe also uses `requests`.
- **Database Fingerprint (`boutique.sqlite`)**:
  `0077e235adc2ca647b484e3083c98a6d7cae3ef3655ce366a299caf13398fec2` (seed `20260925`)

### Environment Setup
```powershell
# Create and activate Python virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install runtime dependencies
pip install requests
```

### API Credentials (Required only for live inference in TD 1)
Keys must be exported strictly into the current shell session memory and never committed to version control:
```powershell
$env:GROQ_API_KEY = "gsk_..."
$env:OPENROUTER_API_KEY = "sk-or-v1-..."
```

---

## 5. Engineering Principles & Guidelines

1. **Trace-Backed Evidence**: Every assertion, accuracy rate, or failure classification must point directly to a verifiable line in `traces-td1.csv` or an executed query on `data/boutique.sqlite`.
2. **Deterministic Ground Truth**: Model answers are never used to establish reference values. All ground truth is verified independently through peer-audited SQL.
3. **Fail-Safe Abstention**: When confidence is insufficient or a voting quorum is not reached, systems must abstain rather than fabricate unverified answers.
4. **Offline Reproducibility**: After TD 1, all consensus voting and routing evaluations run 100% offline using recorded traces, requiring zero API credits.
