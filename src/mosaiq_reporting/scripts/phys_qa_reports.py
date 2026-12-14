"""Legacy script wrapper for Physics QA report generation."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from mosaiq_reporting.cli import main


if __name__ == "__main__":
    raise SystemExit(main())


