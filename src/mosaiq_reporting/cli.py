"""Command-line entrypoint for MOSAIQ Physics QA report generation."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from mosaiq_reporting.config import MosaiqDatabaseConfig
from mosaiq_reporting.connection import MosaiqConnection
from mosaiq_reporting.reports.physics_qa import (
    PhysicsQAReportParameters,
    build_physics_qa_report,
    export_physics_qa_report,
)


def _parse_args() -> argparse.Namespace:
    """Parses CLI arguments for report generation."""
    parser = argparse.ArgumentParser(
        description="Generate MOSAIQ Physics QA reports.",
    )
    parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        default=date(2026, 7, 1),
        help="Inclusive start date in YYYY-MM-DD format (default: 2026-07-01).",
    )
    parser.add_argument(
        "--end-date",
        type=date.fromisoformat,
        default=date.today(),
        help="Inclusive end date in YYYY-MM-DD format (default: today).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.cwd(),
        help="Directory to save generated CSV/XLSX files.",
    )
    parser.add_argument(
        "--driver",
        default=None,
        help="Optional SQL Server ODBC driver override.",
    )
    parser.add_argument(
        "--server",
        default=None,
        help="Optional SQL Server host override.",
    )
    parser.add_argument(
        "--database",
        default=None,
        help="Optional SQL Server database override.",
    )
    args = parser.parse_args()
    if args.end_date < args.start_date:
        parser.error("end date must be on or after start date")
    return args


def main() -> int:
    """Runs the report generator CLI.

    Returns:
        Process exit code.
    """
    args = _parse_args()

    params = PhysicsQAReportParameters(
        start_date=args.start_date,
        end_date=args.end_date,
    )

    env_config = MosaiqDatabaseConfig.from_env()
    config = MosaiqDatabaseConfig(
        driver=args.driver or env_config.driver,
        server=args.server or env_config.server,
        database=args.database or env_config.database,
        trusted_connection=env_config.trusted_connection,
        username=env_config.username,
        password=env_config.password,
    )

    with MosaiqConnection(config) as connection:
        report_data = build_physics_qa_report(connection, params)
        exports = export_physics_qa_report(report_data, args.output_dir)

    print("Report generation completed.")
    for label, file_path in exports.items():
        print(f"{label}: {file_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
