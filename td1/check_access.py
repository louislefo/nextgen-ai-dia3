#!/usr/bin/env python3
"""Check this TD workspace and its model access."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nextgen_ai.check_access import check_database as check_database, main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main(Path(__file__).resolve().parent))
