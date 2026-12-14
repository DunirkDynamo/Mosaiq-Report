"""Legacy utility for inspecting date fields linked to question 60189."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[2]))

from mosaiq_reporting.connection import MosaiqConnection
from mosaiq_reporting.reports.date_diagnostics import (
    DateDiagnosticsParameters,
    build_date_diagnostics,
    export_date_diagnostics,
)


def main() -> int:
    """Runs date field diagnostics and exports summary CSV files.

    Returns:
        Process exit code.
    """
    params = DateDiagnosticsParameters()
    with MosaiqConnection() as connection:
        diagnostics_data = build_date_diagnostics(connection, params)
        exports = export_date_diagnostics(diagnostics_data, Path.cwd())

    summary = diagnostics_data["summary"]
    details = diagnostics_data["details"]

    print("\n=== Date-field summary for Physics QA question 60189 ===")
    print(summary.to_string(index=False))
    print("\n=== Sample records and associated dates ===")
    print(details.to_string(index=False))
    print("\nGenerated files:")
    for label, file_path in exports.items():
        print(f"{label}: {file_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())