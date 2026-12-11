#!/usr/bin/env python3
"""Run the shared read-only SQLite self-checks."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nextgen_ai.sandbox_sqlite import execute_query as execute_query, main  # noqa: E402


if __name__ == "__main__":
    main()
