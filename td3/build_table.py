#!/usr/bin/env python3
"""TD 3: build the configuration table from the traces and the prices of the day.

Run from the root of the repository, no network call, standard library only:

    python td3/build_table.py                                  # table of the day
    python td3/build_table.py --withdrawn openai/gpt-oss-120b  # modified case (Step 5)

Inputs (never modified):
    td1/traces-td1.csv          104 real calls of TD 1 (five models x 20 questions, retries included)
    td3/traces-day-model.csv    20 replayed calls of the day model
    td3/day-prices.csv          dated prices of the paid routes (two updated on 2026-12-02)
    td3/actual-spend-evidence.csv  proof of the plan used when cost_native is empty
    td1/reference-td1.csv       the 20 reference values (read AFTER the vote, never by it)
    td2/skeleton-multi-llm-en.py   vote_k_sur_n of TD 2 (imported, not copied)
    td2/atelier-routage.py         routing rule of TD 2 (imported, not copied)

Outputs:
    td3/configuration-comparison-en.csv   one line per configuration
    td3/cost-calculation-en.csv           one line per call of each configuration
    td3/outcomes-by-question.csv          one line per configuration and question
(with --withdrawn the three files are prefixed "modified-case-": the first table is kept.)

Rules applied (assignment Step 1, Lecture 3 slides 23 to 29):
  * one call = (input tokens x input price + output tokens x output price) / 1,000,000;
    output tokens are tokens_completion, counted once (Groq reasoning tokens are inside);
  * every call is counted in attempts: retries, each member of a quorum;
  * a call refused before any answer (HTTP status, no token counter) costs 0 and is an
    access failure; a call with no status and no counter has a cost of N/A;
  * N/A when a price is missing: the total of the line is N/A, the known subtotal is the
    sum of the calls that can be costed, coverage = costed / known-usage attempts;
  * the cost per question divides by the 20 questions asked;
  * real spend is a separate column: cost_native when the provider gives it, else the plan
    evidence of td3/actual-spend-evidence.csv, else N/A. The two columns are never added.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from decimal import Decimal
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
TD3 = ROOT / "td3"
TRACES_TD1 = ROOT / "td1" / "traces-td1.csv"
TRACES_DAY = TD3 / "traces-day-model.csv"
PRICES = TD3 / "day-prices.csv"
SPEND_EVIDENCE = TD3 / "actual-spend-evidence.csv"
REFERENCE = ROOT / "td1" / "reference-td1.csv"

G120 = ("groq", "openai/gpt-oss-120b")
G20 = ("groq", "openai/gpt-oss-20b")
QWEN = ("groq", "qwen/qwen3.8-27b")
NORTH = ("openrouter", "cohere/north-mini-code:free")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")

CASES = [f"C{i:02d}" for i in range(1, 21)]
QUESTIONS = len(CASES)  # 20 questions asked: the divisor of every cost per question
NA = "N/A"

# (line, configuration, kind, panel, k)
CONFIGURATIONS = [
    (1, "openai/gpt-oss-20b alone", "single", [G20], None),
    (2, "openai/gpt-oss-120b alone", "single", [G120], None),
    (3, "day model alone (inclusionai/ling-3.0-flash-sante:free)", "single", [DAY], None),
    (4, "2-of-3 quorum of TD 2", "quorum", [G120, NORTH, QWEN], 2),
    (5, "2-of-3 quorum of the day", "quorum", [G120, G20, DAY], 2),
    (6, "routing rule of TD 2", "routing", [], None),
    (7, "3-of-5 quorum of the five TD 1 models (optional line)", "quorum", [G120, G20, QWEN, NORTH, DOTS], 3),
]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def key_of(row) -> tuple:
    return (row["provider"], row["model_requested"])


def name_of(key) -> str:
    return f"{key[0]}:{key[1]}"


def fmt(value) -> str:
    """Decimal -> plain string without exponent or trailing zeros; N/A stays N/A."""
    if value is None:
        return NA
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------

def load_traces() -> list:
    rows = []
    for path in (TRACES_TD1, TRACES_DAY):
        with open(path, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                row["_file"] = path.relative_to(ROOT).as_posix()
                rows.append(row)
    return rows


def load_prices() -> dict:
    """model_id -> price line. A price exists only for the exact same model."""
    prices = {}
    with open(PRICES, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            known = row["input_usd_per_million"] != NA and row["output_usd_per_million"] != NA
            prices[row["model_id"]] = {
                "input": Decimal(row["input_usd_per_million"]) if known else None,
                "output": Decimal(row["output_usd_per_million"]) if known else None,
                "date": row["price_date"], "source": row["price_source"],
                "route": row["paid_route"], "status": row["status"],
            }
    return prices


def load_spend_evidence() -> dict:
    """provider -> {"spend": Decimal or None, "evidence": text} for calls with an empty cost_native."""
    out = {}
    with open(SPEND_EVIDENCE, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            spend = None if row["actual_spend_usd_ex_tax"] == NA else Decimal(row["actual_spend_usd_ex_tax"])
            out[row["provider"]] = {"spend": spend, "evidence": row["evidence"]}
    return out


def load_reference() -> dict:
    with open(REFERENCE, newline="", encoding="utf-8") as fh:
        return {row["case_id"]: int(row["revenue_cents"]) for row in csv.DictReader(fh)}


# --------------------------------------------------------------------------
# One call
# --------------------------------------------------------------------------

def refused_call(key, case, status="404") -> dict:
    """Modified case: the model is withdrawn, the call is refused before any answer."""
    return {"provider": key[0], "model_requested": key[1], "case_id": case, "value": "",
            "verdict": "not_executed", "http_status": status, "tokens_prompt": "",
            "tokens_completion": "", "cost_native": "", "attempts": "1", "nature": "modified case",
            "_file": "td3/modified-case-en.md (withdrawn model, HTTP 404)"}


def cost_call(row, prices, spend_evidence) -> dict:
    """Classify one call and cost it. Returns the line written in cost-calculation-en.csv."""
    key = key_of(row)
    price = prices.get(key[1])
    has_tokens = row["tokens_prompt"] != "" and row["tokens_completion"] != ""
    out = {"model": name_of(key), "case_id": row["case_id"], "attempt": row["attempts"],
           "nature": row["nature"], "http_status": row["http_status"] or NA,
           "input_tokens": row["tokens_prompt"] or NA, "output_tokens": row["tokens_completion"] or NA,
           "trace": (f"{row['_file']} cell_id {row['cell_id']} attempt {row['attempts']}"
                     if "cell_id" in row else row["_file"]),
           "input_price": NA, "output_price": NA, "price_date": NA, "price_source": NA}
    if not has_tokens:
        if row["http_status"] not in ("", "200"):
            out.update(kind="access_failure", api=Decimal(0), spend=Decimal(0),
                       note=f"refused before any answer, HTTP {row['http_status']}: costs 0")
        else:
            out.update(kind="unknown", api=None, spend=None,
                       note="no status and no token counter: cost N/A")
        return out
    out["kind"] = "known_usage"
    if price and price["input"] is not None:
        out.update(input_price=fmt(price["input"]), output_price=fmt(price["output"]),
                   price_date=price["date"], price_source=f"{price['route']}, {price['source']}")
        out["api"] = (int(row["tokens_prompt"]) * price["input"]
                      + int(row["tokens_completion"]) * price["output"]) / Decimal(1_000_000)
        out["note"] = ""
    else:
        out["api"] = None
        out["price_date"] = price["date"] if price else NA
        out["price_source"] = (f"{price['route']} ({price['source']})" if price
                               else "no price line for this exact model")
        out["note"] = "no dated price for this exact model: N/A"
    if row["cost_native"] != "":
        out["spend"] = Decimal(row["cost_native"])
        out["spend_evidence"] = "cost_native of the trace line"
    else:
        ev = spend_evidence.get(key[0])
        out["spend"] = ev["spend"] if ev else None
        out["spend_evidence"] = ev["evidence"] if ev else "cost_native empty, no plan evidence"
    return out


# --------------------------------------------------------------------------
# Calls and outcomes of each configuration
# --------------------------------------------------------------------------

class Bench:
    def __init__(self, withdrawn=None):
        self.rows = load_traces()
        self.prices = load_prices()
        self.spend_evidence = load_spend_evidence()
        self.reference = load_reference()
        self.withdrawn = withdrawn  # model id, e.g. "openai/gpt-oss-120b"
        skeleton = load_module("td2_skeleton", ROOT / "td2" / "skeleton-multi-llm-en.py")
        self.vote = lambda proposals, k: skeleton.Orchestrateur.vote_k_sur_n(None, proposals, k)
        self.routing = load_module("td2_routage", ROOT / "td2" / "atelier-routage.py")

    def calls(self, key, case) -> list:
        """Every call sent to the model for the question, in trace order."""
        if self.withdrawn and key[1] == self.withdrawn:
            return [refused_call(key, case)]
        return [r for r in self.rows if key_of(r) == key and r["case_id"] == case]

    def last(self, key, case):
        """Last attempt of the cell: it settles the verdict (same rule as TD 2)."""
        calls = self.calls(key, case)
        return calls[-1] if calls else None

    @staticmethod
    def value_of(row):
        """Integer value when the call returned one, else None (429, 404, rejected SQL)."""
        if row is None or row["verdict"] not in ("correct", "incorrect") or row["value"] in ("", None):
            return None
        return int(row["value"])

    def judge(self, value, case) -> str:
        if value is None:
            return "no answer"
        return "correct" if value == self.reference[case] else "incorrect"

    def single(self, key, case):
        value = self.value_of(self.last(key, case))
        return self.calls(key, case), value, name_of(key)

    def quorum(self, panel, k, case):
        calls, proposals = [], []
        for key in panel:
            calls += self.calls(key, case)
            value = self.value_of(self.last(key, case))
            proposals.append(SimpleNamespace(provider=key[0], model_requested=key[1], value=value,
                                             verdict="executed" if value is not None else "error"))
        result = self.vote(proposals, k)  # the vote never reads the reference
        detail = f"{result['votes']} vote(s) for the leading value, k={k}"
        return calls, (result["value"] if result["consensus"] else None), detail

    def route(self, case):
        """Model called by the TD 2 rule (td2/atelier-routage.py, choose) for the question."""
        rt = self.routing
        family = next(f for f, cells in rt.FAMILIES.items() if case in cells)
        resources = [dict(r) for r in rt.RESOURCES]
        for r in resources:
            if self.withdrawn and r["trace_model"] and r["trace_model"].endswith(":" + self.withdrawn):
                r["available"] = False  # withdrawn: no refill (reset_minutes stays None)
        # use does not change the model called, only the check; no paid budget in the lab
        request = {"family": family, "use": "customer", "can_wait": True,
                   "deadline_minutes": 120, "budget": 0.0}
        eligible = [r for r in resources if rt.evidence(r, family)[0]]
        first = min(eligible, key=lambda r: (r["cash"], r["allocation"], r["preference"])) if eligible else None
        decision = rt.choose(request, resources)
        calls = []
        if first and not first["available"]:
            # the rule sends the question to its first model, the call is refused (HTTP 404)
            provider, model = first["trace_model"].split(":", 1)
            calls += self.calls((provider, model), case)
        if decision["action"] != "run":
            return calls, None, f"{family}: {decision['action']} ({first['id'] if first else 'no eligible route'} unavailable)"
        chosen = next(r for r in resources if r["id"] == decision["resource"])
        provider, model = chosen["trace_model"].split(":", 1)
        key = (provider, model)
        calls += self.calls(key, case)
        return calls, self.value_of(self.last(key, case)), f"{family}: {decision['resource']}"

    def run(self, kind, panel, k, case):
        if kind == "single":
            return self.single(panel[0], case)
        if kind == "quorum":
            return self.quorum(panel, k, case)
        return self.route(case)


TABLE_COLUMNS = [
    "line", "configuration", "panel", "threshold", "nature", "questions_submitted", "attempts",
    "access_failures", "known_usage_attempts", "costed_attempts", "coverage", "input_tokens",
    "output_tokens", "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax",
    "api_equivalent_per_question_usd_ex_tax", "actual_spend_usd_ex_tax", "actual_spend_evidence",
    "correct", "incorrect", "abstentions", "price_date", "price_source", "trace_file", "limitations",
]
CALL_COLUMNS = ["line", "configuration", "case_id", "model", "attempt", "nature", "http_status", "kind",
                "input_tokens", "output_tokens", "input_usd_per_million", "output_usd_per_million",
                "price_date", "price_source", "api_equivalent_usd_ex_tax", "actual_spend_usd_ex_tax",
                "actual_spend_evidence", "trace", "note"]
OUTCOME_COLUMNS = ["line", "configuration", "case_id", "value", "reference", "outcome", "detail"]


def build(withdrawn=None):
    bench = Bench(withdrawn)
    table, call_lines, outcome_lines = [], [], []
    for line, name, kind, panel, k in CONFIGURATIONS:
        costed_calls, outcomes, models = [], {"correct": 0, "incorrect": 0, "no answer": 0}, []
        for case in CASES:
            calls, value, detail = bench.run(kind, panel, k, case)
            outcome = bench.judge(value, case)
            outcomes[outcome] += 1
            outcome_lines.append({"line": line, "configuration": name, "case_id": case,
                                  "value": "" if value is None else value,
                                  "reference": bench.reference[case], "outcome": outcome, "detail": detail})
            for row in calls:
                c = cost_call(row, bench.prices, bench.spend_evidence)
                costed_calls.append(c)
                if c["model"] not in models:
                    models.append(c["model"])
                call_lines.append({
                    "line": line, "configuration": name, "case_id": case, "model": c["model"],
                    "attempt": c["attempt"], "nature": c["nature"], "http_status": c["http_status"],
                    "kind": c["kind"], "input_tokens": c["input_tokens"], "output_tokens": c["output_tokens"],
                    "input_usd_per_million": c["input_price"], "output_usd_per_million": c["output_price"],
                    "price_date": c["price_date"], "price_source": c["price_source"],
                    "api_equivalent_usd_ex_tax": fmt(c["api"]), "actual_spend_usd_ex_tax": fmt(c["spend"]),
                    "actual_spend_evidence": c.get("spend_evidence", "refused call: nothing billed"),
                    "trace": c["trace"], "note": c["note"]})
        assert sum(outcomes.values()) == QUESTIONS, (name, outcomes)

        failures = [c for c in costed_calls if c["kind"] == "access_failure"]
        known = [c for c in costed_calls if c["kind"] == "known_usage"]
        unknown = [c for c in costed_calls if c["kind"] == "unknown"]
        costed = [c for c in known if c["api"] is not None]
        complete = len(costed) == len(known) and not unknown
        subtotal = sum((c["api"] for c in costed), Decimal(0))
        total = subtotal if complete else None
        spend_known = all(c["spend"] is not None for c in costed_calls)
        spend = sum((c["spend"] for c in costed_calls), Decimal(0)) if spend_known else None
        natures = sorted({c["nature"] for c in costed_calls})
        nature = " + ".join(natures)
        uncosted = sorted({c["model"] for c in known if c["api"] is None})
        priced = sorted({(c["model"], c["input_price"], c["output_price"], c["price_date"], c["price_source"])
                         for c in costed})
        limits = []
        if uncosted:
            limits.append("no dated price for the exact same model: " + ", ".join(uncosted)
                          + "; the known subtotal is not the cost of the configuration")
        if not known:
            limits.append("no call returned an answer: no token counter, cost of the refused calls is 0")
        if failures:
            statuses = sorted({c["http_status"] for c in failures})
            limits.append(f"{len(failures)} call(s) refused before any answer (HTTP {', '.join(statuses)}): counted, cost 0")
        if "replay" in natures:
            limits.append("replay lines keep the counters of the run of 2026-09-25: not a consumption of the day")
        if spend is None:
            limits.append("real spend N/A: cost_native is empty on the Groq calls and no dated proof of the "
                          "plan is in the repository (td3/actual-spend-evidence.csv)")
        if kind == "routing":
            limits.append("one model per question, the first model the rule calls; the check of the use case is not in this line")
        limits.append("20 questions of the test bench, one batch")
        if kind == "single":
            panel_text, threshold = name_of(panel[0]), "none (one model)"
        elif kind == "quorum":
            panel_text, threshold = "; ".join(name_of(p) for p in panel), f"{k} of {len(panel)}"
        else:
            panel_text, threshold = "; ".join(models), "none (one model per question, td2/atelier-routage.py choose)"
        if known:
            subtotal_text = "not needed (total complete)" if complete else (fmt(subtotal) if costed else NA)
            coverage = f"{len(costed)}/{len(known)}"
        else:
            subtotal_text, coverage = "not needed (total complete)", "N/A (0 known-usage attempt)"
        table.append({
            "line": line, "configuration": name, "panel": panel_text, "threshold": threshold,
            "nature": nature, "questions_submitted": QUESTIONS, "attempts": len(costed_calls),
            "access_failures": len(failures), "known_usage_attempts": len(known),
            "costed_attempts": len(costed), "coverage": coverage,
            "input_tokens": sum(int(c["input_tokens"]) for c in known),
            "output_tokens": sum(int(c["output_tokens"]) for c in known),
            "api_equivalent_usd_ex_tax": fmt(total),
            "known_subtotal_usd_ex_tax": subtotal_text,
            "api_equivalent_per_question_usd_ex_tax": fmt(total / QUESTIONS) if total is not None else NA,
            "actual_spend_usd_ex_tax": fmt(spend),
            "actual_spend_evidence": "; ".join(sorted({c.get("spend_evidence", "refused call: nothing billed")
                                                        for c in costed_calls})),
            "correct": outcomes["correct"], "incorrect": outcomes["incorrect"],
            "abstentions": outcomes["no answer"],
            "price_date": "; ".join(sorted({p[3] for p in priced})) or NA,
            "price_source": " | ".join(f"{p[0]} {p[1]}/{p[2]} USD per M ({p[4]}, {p[3]})" for p in priced) or NA,
            "trace_file": "; ".join(sorted({c["trace"].split(" cell_id ")[0] for c in costed_calls})),
            "limitations": "; ".join(limits),
        })
    return table, call_lines, outcome_lines


def csv_text(columns: list, lines: list) -> str:
    with StringIO(newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(lines)
        return fh.getvalue()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--withdrawn", metavar="MODEL_ID",
                        help="modified case: every call to this model is refused (HTTP 404)")
    parser.add_argument("--check", action="store_true",
                        help="do not write: fail if the committed files differ from the computation")
    args = parser.parse_args()
    if args.check:
        sys.dont_write_bytecode = True
    prefix = "modified-case-" if args.withdrawn else ""
    table, call_lines, outcome_lines = build(args.withdrawn)
    targets = [(TD3 / f"{prefix}configuration-comparison-en.csv", TABLE_COLUMNS, table),
               (TD3 / f"{prefix}cost-calculation-en.csv", CALL_COLUMNS, call_lines),
               (TD3 / f"{prefix}outcomes-by-question.csv", OUTCOME_COLUMNS, outcome_lines)]
    status = 0
    for path, columns, lines in targets:
        csv_content = csv_text(columns, lines)
        if args.check:
            same = path.is_file() and path.read_text(encoding="utf-8") == csv_content
            print(("OK   " if same else "DIFF ") + path.relative_to(ROOT).as_posix())
            status |= 0 if same else 1
        else:
            path.write_bytes(csv_content.encode("utf-8"))
            print("wrote", path.relative_to(ROOT).as_posix())
    print()
    print(f"{'line':<5}{'attempts':>9}{'refused':>8}{'known':>6}{'costed':>7}{'in':>7}{'out':>7}"
          f"{'api_equivalent':>16}{'per_question':>14}{'spend':>7}  right/wrong/none  configuration")
    for t in table:
        print(f"{t['line']:<5}{t['attempts']:>9}{t['access_failures']:>8}{t['known_usage_attempts']:>6}"
              f"{t['costed_attempts']:>7}{t['input_tokens']:>7}{t['output_tokens']:>7}"
              f"{t['api_equivalent_usd_ex_tax']:>16}{t['api_equivalent_per_question_usd_ex_tax']:>14}"
              f"{t['actual_spend_usd_ex_tax']:>7}  {t['correct']:>2}/{t['incorrect']}/{t['abstentions']:<12}"
              f"{t['configuration']}")
    return status


if __name__ == "__main__":
    sys.exit(main())
