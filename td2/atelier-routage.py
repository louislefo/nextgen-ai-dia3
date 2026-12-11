#!/usr/bin/env python3
"""Run the TD2 routing simulator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from td2.routing import choose as choose, main  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(main())
