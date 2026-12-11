# Review 2 — Simulator and eligibility verification

The TD2 verification audit rebuilt the 40 family-accuracy results from the TD1 traces and reran all 11 simulator scenarios. The decisions matched the committed [after-adaptation output](simulator-after.jsonl). [Audit finding F4](../../reviews/crosscheck-07.md#f4---step-3-was-approved-before-it-existed-and-is-now-delivered-and-verified)

Run `python3 td2/qa/verify-td2.py` from the repository root and look for `pair_c_rates` and `pair_c_simulator`.
