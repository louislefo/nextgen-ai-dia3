# Course laboratory repository

The repository holds the DIA 3 Group 2 benchmark on 20 SQL questions. Each TD
report links results to raw traces, reference values and reproducible calculations.

## Run and verify

- Use Python 3.10 or later. Run the commands from the repository root.
- `python3 -B td1/verify-data.py` verifies the benchmark data.
- From the repository root, `python3 td3/build_table.py --check` verifies the baseline CSVs.
- `python3 td3/build_table.py --withdrawn openai/gpt-oss-120b --check` verifies the scenario CSVs.
- `python3 td3/analysis.py` reproduces the thresholds and uncertainty estimates.
- `python3 -B td2/qa/verify-td2.py` runs the existing regression checks offline.

## Conventions

- The TD1 and TD2 kit scripts are entry points for the shared `nextgen_ai` package.
  Keep the TD2 routing rule in `td2/routing.py`. TD3 imports the same rule and vote.
- Keep the TD2 work in `A-quorum/`, `B-consensus/` and `C-routing/` under `td2/`.
  Moodle expects `README.md`, `review-1.md` and `review-2.md` in each folder.
- Keep all attempts in the traces. Pick the last attempt per model and question for scoring.
- Distinguish recorded calls, replays and simulated refusals in results. Date prices and
  preserve both the API equivalent and actual spend. Use N/A for an unknown price.
- Keep the TD3 baseline separate from the withdrawal scenario. The submitted commit
  fixes the reviewed version of the repository.
