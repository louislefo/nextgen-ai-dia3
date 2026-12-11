#!/usr/bin/env python3
"""TD 3, Step 3: tipping points and uncertainty, from the committed configuration table.

Run from the root of the repository, after td3/build_table.py:

    python td3/analysis.py

Reads td3/configuration-comparison-en.csv and td3/cost-calculation-en.csv, prints every
figure of td3/analysis.md. The cost of an error and the cost of an abstention are the
two values of td3/decision.md (example values of Lecture 3).
"""
import csv
import math
from decimal import Decimal
from pathlib import Path

TD3 = Path(__file__).resolve().parent
ERROR_USD = Decimal(200)      # figure shown to a customer
ABSTENTION_USD = Decimal(2)   # a person answers by hand
N = 20
Z = 1.96


def table():
    with open(TD3 / "configuration-comparison-en.csv", newline="", encoding="utf-8") as fh:
        return {int(r["line"]): r for r in csv.DictReader(fh)}


def calls(line):
    with open(TD3 / "cost-calculation-en.csv", newline="", encoding="utf-8") as fh:
        return [r for r in csv.DictReader(fh) if int(r["line"]) == line]


def wilson(wrong, n=N, z=Z):
    p = wrong / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), centre + half


def total(row, error_rate=None):
    calls_q = Decimal(row["api_equivalent_per_question_usd_ex_tax"])
    wrong = Decimal(row["incorrect"]) / N if error_rate is None else Decimal(str(error_rate))
    return calls_q + wrong * ERROR_USD + Decimal(row["abstentions"]) / N * ABSTENTION_USD


def main():
    t = table()
    l1, l2, l6 = t[1], t[2], t[6]
    c1, c2, c6 = (Decimal(r["api_equivalent_per_question_usd_ex_tax"]) for r in (l1, l2, l6))

    print("== Tipping point 1: cost of an error E, line 1 (gpt-oss-20b alone) against line 2 (gpt-oss-120b alone)")
    dw = int(l1["incorrect"]) - int(l2["incorrect"])
    da = int(l2["abstentions"]) - int(l1["abstentions"])
    print(f"calls per question: line 1 {c1}, line 2 {c2}, difference {c2 - c1}")
    print(f"wrong answers: line 1 {l1['incorrect']} of 20, line 2 {l2['incorrect']} of 20; "
          f"no answer: {l1['abstentions']} and {l2['abstentions']} of 20")
    e = ((c2 - c1) + Decimal(da) / N * ABSTENTION_USD) / (Decimal(dw) / N)
    print(f"{dw}/20 x E = {c2 - c1} + {da}/20 x {ABSTENTION_USD}  =>  E = {e} USD")
    print(f"check: total line 1 at E = {c1 + Decimal(l1['incorrect']) / N * e}, total line 2 = {c2}")

    print("\n== Tipping point 2: output price of qwen/qwen3.8-27b, line 6 (routing rule) against line 2")
    qwen = [r for r in calls(6) if r["model"] == "groq:qwen/qwen3.8-27b"]
    others = sum(Decimal(r["api_equivalent_usd_ex_tax"]) for r in calls(6) if r not in qwen)
    q_in = sum(int(r["input_tokens"]) for r in qwen)
    q_out = sum(int(r["output_tokens"]) for r in qwen)
    p_in = Decimal(qwen[0]["input_usd_per_million"])
    p_out = Decimal(qwen[0]["output_usd_per_million"])
    total2 = Decimal(l2["api_equivalent_usd_ex_tax"])
    print(f"line 6: {len(qwen)} qwen calls ({', '.join(r['case_id'] for r in qwen)}), {q_in} input and {q_out} output tokens; "
          f"other calls of the line: {others} USD; line 2 total: {total2} USD")
    p = (total2 - others - q_in * p_in / 1_000_000) * 1_000_000 / q_out
    print(f"{others} + ({q_in} x {p_in} + {q_out} x P) / 1,000,000 = {total2}  =>  P = {p:.4f} USD per million output tokens "
          f"(price of the day: {p_out})")

    print("\n== Uncertainty: Wilson 95 % interval, n = 20, z = 1.96")
    for wrong in (0, 1, 2):
        lo, hi = wilson(wrong)
        print(f"{wrong} wrong of 20: {lo * 100:.1f} % to {hi * 100:.1f} %  (upper bound {hi:.6f})")
    _, hi0 = wilson(int(l2["incorrect"]))
    lo2, hi2 = wilson(int(l1["incorrect"]))
    print(f"\nline 2 read again at its upper bound {hi0:.4f}:")
    print(f"  no check:   {c2} + {hi0:.4f} x {ERROR_USD} = {float(c2) + hi0 * float(ERROR_USD):.4f} USD per question")
    print(f"  with check: {c2} + {hi0:.4f} x {ABSTENTION_USD} = {float(c2) + hi0 * float(ABSTENTION_USD):.4f} USD per question "
          f"(a wrong value stopped by the check becomes an abstention)")
    print(f"line 1 at its bounds {lo2:.4f} and {hi2:.4f}: "
          f"{float(c1) + lo2 * float(ERROR_USD):.4f} to {float(c1) + hi2 * float(ERROR_USD):.4f} USD per question")
    print(f"observed totals: line 1 {total(l1)}, line 2 {total(l2)}, line 6 {total(l6)}")


if __name__ == "__main__":
    main()
