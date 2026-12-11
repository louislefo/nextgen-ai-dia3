#!/usr/bin/env python3
"""Offline verification harness for TD 3 Pair A deliverables.

Run from the root of the repository (standard library only, no network call):

    python td3/verify_td3.py

Checks all invariants from td3/PLAN.md Section 6 across both the baseline
configuration table and the Step 5 modified-case table (gpt-oss-120b withdrawn).
"""
from __future__ import annotations

import csv
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TD3 = ROOT / "td3"
BASELINE_TABLE = TD3 / "configuration-comparison-en.csv"
MODIFIED_TABLE = TD3 / "modified-case-configuration-comparison-en.csv"
COST_LEDGER = TD3 / "cost-calculation-en.csv"


def load_csv(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def check_table_invariants(path: Path, label: str) -> list[str]:
    errors: list[str] = []
    rows = load_csv(path)
    if len(rows) < 6:
        errors.append(f"[{label}] Expected at least 6 configuration lines, got {len(rows)}")
    for row in rows:
        line = row["line"]
        c = int(row["correct"])
        w = int(row["incorrect"])
        a = int(row["abstentions"])
        if c + w + a != 20:
            errors.append(f"[{label}] Line {line}: correct({c}) + incorrect({w}) + abstentions({a}) != 20")

        total_str = row["api_equivalent_usd_ex_tax"]
        per_q_str = row["api_equivalent_per_question_usd_ex_tax"]
        if total_str == "N/A":
            if per_q_str != "N/A":
                errors.append(f"[{label}] Line {line}: total is N/A but per-question is {per_q_str}")
        else:
            expected_per_q = Decimal(total_str) / Decimal(20)
            if Decimal(per_q_str) != expected_per_q:
                errors.append(
                    f"[{label}] Line {line}: per-question {per_q_str} != {total_str}/20 ({expected_per_q})"
                )

        attempts = int(row["attempts"])
        failures = int(row["access_failures"])
        known = int(row["known_usage_attempts"])
        if failures + known > attempts:
            errors.append(
                f"[{label}] Line {line}: access_failures({failures}) + known_usage({known}) > attempts({attempts})"
            )
    return errors


def check_hand_computed_c11() -> list[str]:
    errors: list[str] = []
    rows = load_csv(COST_LEDGER)
    matches = [
        r for r in rows
        if r.get("line") == "2" and r.get("case_id") == "C11" and r.get("model_requested") == "openai/gpt-oss-120b"
    ]
    if not matches:
        return ["[Hand check C11] Row (line=2, case_id=C11, openai/gpt-oss-120b) not found in cost-calculation-en.csv"]
    row = matches[0]
    expected = Decimal("0.00050605")
    actual = Decimal(row["api_equivalent_usd_ex_tax"])
    if actual != expected:
        errors.append(f"[Hand check C11] Expected {expected}, got {actual}")
    return errors


def check_modified_case_line2() -> list[str]:
    errors: list[str] = []
    rows = load_csv(MODIFIED_TABLE)
    line2 = [r for r in rows if r["line"] == "2"]
    if not line2:
        return ["[Modified case] Line 2 not found"]
    r = line2[0]
    checks = [
        ("attempts", "20"),
        ("access_failures", "20"),
        ("known_usage_attempts", "0"),
        ("abstentions", "20"),
        ("correct", "0"),
        ("incorrect", "0"),
    ]
    for col, want in checks:
        if r[col] != want:
            errors.append(f"[Modified case] Line 2 {col}={r[col]}, expected {want}")
    if Decimal(r["api_equivalent_usd_ex_tax"]) != Decimal("0"):
        errors.append(f"[Modified case] Line 2 cost={r['api_equivalent_usd_ex_tax']}, expected 0")
    return errors


def check_build_reproducibility() -> list[str]:
    errors: list[str] = []
    for args in (
        [sys.executable, str(TD3 / "build_table.py"), "--check"],
        [sys.executable, str(TD3 / "build_table.py"), "--withdrawn", "openai/gpt-oss-120b", "--check"],
    ):
        proc = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
        if proc.returncode != 0:
            errors.append(f"[Reproducibility] {' '.join(args)} failed:\n{proc.stderr or proc.stdout}")
    return errors


def main() -> int:
    all_errors: list[str] = []
    checks = [
        ("Baseline table invariants (sum=20, div=20, N/A rules)", lambda: check_table_invariants(BASELINE_TABLE, "baseline")),
        ("Modified-case table invariants (sum=20, div=20, N/A rules)", lambda: check_table_invariants(MODIFIED_TABLE, "modified")),
        ("Hand-computed call C11 (gpt-oss-120b = 0.00050605 USD)", check_hand_computed_c11),
        ("Modified-case Line 2 (20 HTTP 404 refusals, 0 tokens, 0 USD)", check_modified_case_line2),
        ("Offline rebuild --check (baseline + modified case)", check_build_reproducibility),
    ]
    for name, fn in checks:
        errs = fn()
        status = "PASS" if not errs else "FAIL"
        print(f"[{status}] {name}")
        for e in errs:
            print(f"  - {e}")
        all_errors.extend(errs)

    if all_errors:
        print(f"\nFAILED: {len(all_errors)} error(s) found.")
        return 1
    print(f"\nALL {len(checks)} CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
