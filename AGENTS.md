# Course laboratory repository

The repository holds the DIA 3 Group 2 benchmark on 20 SQL questions. Each TD
report links results to raw traces, reference values and reproducible calculations.

## Run and verify

- From the repository root, `python3 td3/build_table.py --check` verifies the baseline CSVs.
- `python3 td3/build_table.py --withdrawn openai/gpt-oss-120b --check` verifies the scenario CSVs.
- `python3 td3/analysis.py` reproduces the thresholds and uncertainty estimates.
- `python3 -B td2/qa/verify-td2.py` runs the existing regression checks offline.

## Conventions

- Keep all attempts in the traces. Pick the last attempt per model and question for scoring.
- Distinguish recorded calls, replays and simulated refusals in results. Date prices and
  preserve both the API equivalent and actual spend. Use N/A for an unknown price.
- Keep the TD3 baseline separate from the withdrawal scenario. The submitted commit
  fixes the reviewed version of the repository.
