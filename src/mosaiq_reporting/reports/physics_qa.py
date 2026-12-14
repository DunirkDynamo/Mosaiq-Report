"""Physics QA report data extraction and export helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import pyodbc


@dataclass(frozen=True)
class PhysicsQAReportParameters:
    """Defines report scope for Physics QA reporting queries.

    Attributes:
        cutoff_date: Inclusive date cutoff for time-scoped report sections.
        question_id: Observe question OBD_ID to aggregate.
        physics_qa_view_id: MOSAIQ view OBD_ID for the Physics QA form.
    """

    cutoff_date: date = date(2026, 7, 1)
    question_id: int = 60189
    physics_qa_view_id: int = 53352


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
        WHERE o.OBD_ID = {params.question_id}
          AND r.View_OBD_ID = {params.physics_qa_view_id}
        GROUP BY
            d.OBD_ID,
            d.Label
        ORDER BY
            COUNT(*) DESC,
            d.Label;
        """,
        connection,
    )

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
        WHERE o.OBD_ID = {params.question_id}
          AND r.View_OBD_ID = {params.physics_qa_view_id}
          AND r.Obs_DtTm >= '{params.cutoff_date.isoformat()}'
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

    forms = pd.read_sql_query(
        f"""
        SELECT
            COUNT(DISTINCT r.OBR_ID) AS FormsSinceCutoff,
            MIN(r.Obs_DtTm) AS EarliestObsDate,
            MAX(r.Obs_DtTm) AS LatestObsDate
        FROM dbo.ObsReq r
        WHERE r.View_OBD_ID = {params.physics_qa_view_id}
          AND r.Obs_DtTm >= '{params.cutoff_date.isoformat()}';
        """,
        connection,
    )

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
        WHERE o.OBD_ID = {params.question_id}
          AND r.View_OBD_ID = {params.physics_qa_view_id}
          AND r.Obs_DtTm >= '{params.cutoff_date.isoformat()}'
        ORDER BY
            r.Obs_DtTm,
            o.OBX_ID;
        """,
        connection,
    )

    return {
        "overall": overall,
        "monthly": monthly,
        "forms": forms,
        "details": details,
    }


def export_physics_qa_report(
    report_data: dict[str, pd.DataFrame],
    output_dir: Path,
    timestamp: datetime | None = None,
) -> dict[str, Path]:
    """Exports report datasets to CSVs and one Excel workbook.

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
        "forms_csv": output_dir / f"Physics_QA_Form_Usage_{stamp}.csv",
        "details_csv": output_dir / f"Physics_QA_Detailed_Records_{stamp}.csv",
        "excel": output_dir / f"Physics_QA_Report_{stamp}.xlsx",
    }

    report_data["overall"].to_csv(exports["overall_csv"], index=False)
    report_data["monthly"].to_csv(exports["monthly_csv"], index=False)
    report_data["forms"].to_csv(exports["forms_csv"], index=False)
    report_data["details"].to_csv(exports["details_csv"], index=False)

    with pd.ExcelWriter(exports["excel"], engine="openpyxl") as writer:
        report_data["overall"].to_excel(
            writer,
            sheet_name="Overall Tally",
            index=False,
        )
        report_data["monthly"].to_excel(
            writer,
            sheet_name="Monthly Tally",
            index=False,
        )
        report_data["forms"].to_excel(
            writer,
            sheet_name="Form Usage",
            index=False,
        )
        report_data["details"].to_excel(
            writer,
            sheet_name="Detailed Records",
            index=False,
        )

    return exports
