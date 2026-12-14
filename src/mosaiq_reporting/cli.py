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
        "--cutoff-date",
        default="2026-07-01",
        help="Inclusive date cutoff in YYYY-MM-DD format (default: 2026-07-01).",
    )
    parser.add_argument(
        "--question-id",
        type=int,
        default=60189,
        help="MOSAIQ Observe question OBD_ID (default: 60189).",
    )
    parser.add_argument(
        "--view-id",
        type=int,
        default=53352,
        help="MOSAIQ Physics QA view OBD_ID (default: 53352).",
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
    return parser.parse_args()


def main() -> int:
    """Runs the report generator CLI.

    Returns:
        Process exit code.
    """
    args = _parse_args()

    cutoff_date = date.fromisoformat(args.cutoff_date)
    params = PhysicsQAReportParameters(
        cutoff_date=cutoff_date,
        question_id=args.question_id,
        physics_qa_view_id=args.view_id,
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
