"""Date diagnostics data extraction and export helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import pandas as pd
import pyodbc


@dataclass(frozen=True)
class DateDiagnosticsParameters:
    """Defines scope for ObsReq date diagnostics queries.

    Attributes:
        question_id: Observe question OBD_ID to inspect.
        view_id: MOSAIQ view OBD_ID used to filter forms.
        sample_size: Number of most-recent detail rows to include.
    """

    question_id: int = 60189
    view_id: int = 53352
    sample_size: int = 50


def build_date_diagnostics(
    connection: pyodbc.Connection,
    params: DateDiagnosticsParameters,
) -> dict[str, pd.DataFrame]:
    """Builds summary and detailed date diagnostics datasets.

    Args:
        connection: Active pyodbc connection.
        params: Diagnostic query parameters.

    Returns:
        Dict containing summary and detail dataframes.
    """
    summary = pd.read_sql_query(
        f"""
        SELECT
            COUNT(*) AS TotalRecords,

            SUM(CASE WHEN r.Create_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS CreateDate_Count,
            MIN(r.Create_DtTm) AS CreateDate_Min,
            MAX(r.Create_DtTm) AS CreateDate_Max,

            SUM(CASE WHEN r.Edit_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS EditDate_Count,
            MIN(r.Edit_DtTm) AS EditDate_Min,
            MAX(r.Edit_DtTm) AS EditDate_Max,

            SUM(CASE WHEN r.Obs_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS ObsDate_Count,
            MIN(r.Obs_DtTm) AS ObsDate_Min,
            MAX(r.Obs_DtTm) AS ObsDate_Max,

            SUM(CASE WHEN r.Results_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS ResultsDate_Count,
            MIN(r.Results_DtTm) AS ResultsDate_Min,
            MAX(r.Results_DtTm) AS ResultsDate_Max,

            SUM(CASE WHEN r.Sanct_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS SanctDate_Count,
            MIN(r.Sanct_DtTm) AS SanctDate_Min,
            MAX(r.Sanct_DtTm) AS SanctDate_Max,

            SUM(CASE WHEN r.Sch_DtTm IS NOT NULL
                     THEN 1 ELSE 0 END) AS ScheduledDate_Count,
            MIN(r.Sch_DtTm) AS ScheduledDate_Min,
            MAX(r.Sch_DtTm) AS ScheduledDate_Max
        FROM dbo.Observe o
        INNER JOIN dbo.ObsReq r
            ON o.OBR_SET_ID = r.OBR_ID
        WHERE o.OBD_ID = {params.question_id}
          AND r.View_OBD_ID = {params.view_id}
        """,
        connection,
    )

    details = pd.read_sql_query(
        f"""
        SELECT TOP {params.sample_size}
            o.OBX_ID,
            o.OBD_ID,
            o.OBR_SET_ID,
            r.View_OBD_ID,
            r.Create_DtTm,
            r.Edit_DtTm,
            r.Obs_DtTm,
            r.Results_DtTm,
            r.Sanct_DtTm,
            r.Sch_DtTm,
            r.Obs_End_DtTm,
            r.Rcvd_DtTm
        FROM dbo.Observe o
        INNER JOIN dbo.ObsReq r
            ON o.OBR_SET_ID = r.OBR_ID
        WHERE o.OBD_ID = {params.question_id}
          AND r.View_OBD_ID = {params.view_id}
        ORDER BY r.Create_DtTm DESC
        """,
        connection,
    )

    return {"summary": summary, "details": details}


def export_date_diagnostics(
    diagnostics_data: dict[str, pd.DataFrame],
    output_dir: Path,
    timestamp: datetime | None = None,
) -> dict[str, Path]:
    """Exports date diagnostics datasets to CSV files.

    Args:
        diagnostics_data: Dataframes produced by build_date_diagnostics.
        output_dir: Directory for generated files.
        timestamp: Optional timestamp for deterministic filenames.

    Returns:
        Dict of export targets keyed by export label.
    """
    now = timestamp or datetime.now()
    stamp = now.strftime("%Y%m%d_%H%M%S")
    output_dir.mkdir(parents=True, exist_ok=True)

    exports = {
        "summary_csv": output_dir / f"MOSAIQ_QA_Date_Summary_{stamp}.csv",
        "details_csv": output_dir / f"MOSAIQ_QA_Date_Details_{stamp}.csv",
    }

    diagnostics_data["summary"].to_csv(exports["summary_csv"], index=False)
    diagnostics_data["details"].to_csv(exports["details_csv"], index=False)
    return exports
