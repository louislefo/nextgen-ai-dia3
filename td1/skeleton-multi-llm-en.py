#!/usr/bin/env python3
"""Run the shared multi-model runner against this TD workspace."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nextgen_ai.orchestrator import Orchestrateur as Orchestrateur, main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main(Path(__file__).resolve().parent))
