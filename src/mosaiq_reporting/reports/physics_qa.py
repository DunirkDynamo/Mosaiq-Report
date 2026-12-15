"""Physics QA report data extraction and export helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Final

import pandas as pd
import pyodbc

QUESTION_ID: Final = 60189
PHYSICS_QA_VIEW_ID: Final = 53352


@dataclass(frozen=True)
class PhysicsQAReportParameters:
    """Defines report scope for Physics QA reporting queries.

    Attributes:
        start_date: Inclusive first date for the report.
        end_date: Inclusive last date for the report.
    """

    start_date: date = date(2026, 7, 1)
    end_date: date = field(default_factory=date.today)

    def __post_init__(self) -> None:
        """Rejects date ranges with an end before the start."""
        if self.end_date < self.start_date:
            raise ValueError("End date must be on or after start date.")


def build_physics_qa_report(
    connection: pyodbc.Connection,
    params: PhysicsQAReportParameters,
) -> dict[str, pd.DataFrame]:
    """Builds all report datasets from a live MOSAIQ connection.

    Args:
        connection: Active pyodbc connection.
        params: Report query parameters.

    Returns:
        Dict containing report dataframes keyed by logical section name.
    """
    date_filter = f"AND r.Obs_DtTm >= '{params.start_date.isoformat()}'"
    if params.end_date < date.max:
        end_exclusive = params.end_date + timedelta(days=1)
        date_filter += f"\n          AND r.Obs_DtTm < '{end_exclusive.isoformat()}'"

    overall = pd.read_sql_query(
        f"""
        SELECT
            d.OBD_ID AS Answer_ID,
            d.Label AS Answer_Text,
            COUNT(*) AS Count
        FROM dbo.Observe o
        INNER JOIN dbo.ObsReq r
            ON o.OBR_SET_ID = r.OBR_ID
        INNER JOIN dbo.ObsDef d
            ON o.Obs_Choice = d.OBD_ID
        WHERE o.OBD_ID = {QUESTION_ID}
          AND r.View_OBD_ID = {PHYSICS_QA_VIEW_ID}
          {date_filter}
        GROUP BY
            d.OBD_ID,
            d.Label
        ORDER BY
            COUNT(*) DESC,
            d.Label;
        """,
        connection,
    )
    total = overall["Count"].sum()
    overall["Answer_ID"] = overall["Answer_ID"].astype("Int64")
    overall["Percentage"] = (
        (overall["Count"] * 100 / total).round(2) if total else float("nan")
    )
    overall.loc[len(overall)] = {
        "Answer_ID": None,
        "Answer_Text": "Total",
        "Count": total,
        "Percentage": 100.0 if total else float("nan"),
    }

    monthly = pd.read_sql_query(
        f"""
        SELECT
            YEAR(r.Obs_DtTm) AS Year,
            MONTH(r.Obs_DtTm) AS Month,
            d.OBD_ID AS Answer_ID,
            d.Label AS Answer_Text,
            COUNT(*) AS Count
        FROM dbo.Observe o
        INNER JOIN dbo.ObsReq r
            ON o.OBR_SET_ID = r.OBR_ID
        INNER JOIN dbo.ObsDef d
            ON o.Obs_Choice = d.OBD_ID
        WHERE o.OBD_ID = {QUESTION_ID}
          AND r.View_OBD_ID = {PHYSICS_QA_VIEW_ID}
          {date_filter}
        GROUP BY
            YEAR(r.Obs_DtTm),
            MONTH(r.Obs_DtTm),
            d.OBD_ID,
            d.Label
        ORDER BY
            YEAR(r.Obs_DtTm),
            MONTH(r.Obs_DtTm),
            d.Label;
        """,
        connection,
    )
    if not monthly.empty:
        monthly["Year-Month"] = (
            monthly["Year"].astype(str)
            + "-"
            + monthly["Month"].astype(str).str.zfill(2)
        )
        monthly = monthly[
            [
                "Year-Month",
                "Year",
                "Month",
                "Answer_ID",
                "Answer_Text",
                "Count",
            ]
        ]

    details = pd.read_sql_query(
        f"""
        SELECT
            o.OBX_ID,
            o.OBD_ID AS Question_ID,
            d.OBD_ID AS Answer_ID,
            d.Label AS Answer_Text,
            o.OBR_SET_ID,
            r.Obs_DtTm
        FROM dbo.Observe o
        INNER JOIN dbo.ObsReq r
            ON o.OBR_SET_ID = r.OBR_ID
        INNER JOIN dbo.ObsDef d
            ON o.Obs_Choice = d.OBD_ID
        WHERE o.OBD_ID = {QUESTION_ID}
          AND r.View_OBD_ID = {PHYSICS_QA_VIEW_ID}
          {date_filter}
        ORDER BY
            r.Obs_DtTm,
            o.OBX_ID;
        """,
        connection,
    )

    return {
        "overall": overall,
        "monthly": monthly,
        "details": details,
    }


def export_physics_qa_report(
    report_data: dict[str, pd.DataFrame],
    output_dir: Path,
    timestamp: datetime | None = None,
) -> dict[str, Path]:
    """Exports report datasets to CSV files.

    Args:
        report_data: Dataframes produced by build_physics_qa_report.
        output_dir: Directory for all export files.
        timestamp: Optional timestamp for deterministic filenames.

    Returns:
        Dict of export targets keyed by export label.
    """
    now = timestamp or datetime.now()
    stamp = now.strftime("%Y%m%d_%H%M%S")
    output_dir.mkdir(parents=True, exist_ok=True)

    exports = {
        "overall_csv": output_dir / f"Physics_QA_Overall_Tally_{stamp}.csv",
        "monthly_csv": output_dir / f"Physics_QA_Monthly_Tally_{stamp}.csv",
        "details_csv": output_dir / f"Physics_QA_Detailed_Records_{stamp}.csv",
    }

    report_data["overall"].to_csv(exports["overall_csv"], index=False)
    report_data["monthly"].to_csv(exports["monthly_csv"], index=False)
    report_data["details"].to_csv(exports["details_csv"], index=False)

    return exports
