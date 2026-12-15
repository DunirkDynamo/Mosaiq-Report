"""Tests for Physics QA reporting."""

import csv
import tempfile
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest.mock import patch, sentinel

import pandas as pd

from mosaiq_reporting.reports.physics_qa import (
    PhysicsQAReportParameters,
    build_physics_qa_report,
    export_physics_qa_report,
)


class OverallTallyTests(unittest.TestCase):
    """Tests the overall tally output."""

    def build_and_export(self, overall: pd.DataFrame) -> list[dict[str, str]]:
        """Builds and exports report data with stubbed SQL results."""
        monthly = pd.DataFrame(columns=["Year", "Month", "Answer_ID", "Answer_Text", "Count"])
        details = pd.DataFrame(columns=["OBX_ID"])
        with patch(
            "mosaiq_reporting.reports.physics_qa.pd.read_sql_query",
            side_effect=[overall, monthly, details],
        ) as query:
            data = build_physics_qa_report(sentinel.connection, PhysicsQAReportParameters())

        self.assertEqual(query.call_count, 3)
        pd.testing.assert_frame_equal(data["monthly"], monthly)
        pd.testing.assert_frame_equal(data["details"], details)
        with tempfile.TemporaryDirectory() as directory:
            exports = export_physics_qa_report(
                data, Path(directory), datetime(2026, 12, 15)
            )
            with exports["overall_csv"].open(newline="", encoding="utf-8") as file:
                return list(csv.DictReader(file))

    def test_percentages_and_total_are_exported(self) -> None:
        rows = self.build_and_export(
            pd.DataFrame(
                {
                    "Answer_ID": [11, 12],
                    "Answer_Text": ["First", "Second"],
                    "Count": [2, 1],
                }
            )
        )
        self.assertEqual(
            rows,
            [
                {"Answer_ID": "11", "Answer_Text": "First", "Count": "2", "Percentage": "66.67"},
                {"Answer_ID": "12", "Answer_Text": "Second", "Count": "1", "Percentage": "33.33"},
                {"Answer_ID": "", "Answer_Text": "Total", "Count": "3", "Percentage": "100.0"},
            ],
        )

    def test_empty_tally_has_zero_total_and_no_percentage(self) -> None:
        rows = self.build_and_export(
            pd.DataFrame(columns=["Answer_ID", "Answer_Text", "Count"])
        )
        self.assertEqual(
            rows,
            [{"Answer_ID": "", "Answer_Text": "Total", "Count": "0", "Percentage": ""}],
        )

    def test_queries_always_use_fixed_question_and_view(self) -> None:
        overall = pd.DataFrame(columns=["Answer_ID", "Answer_Text", "Count"])
        monthly = pd.DataFrame(columns=["Year", "Month", "Answer_ID", "Answer_Text", "Count"])
        details = pd.DataFrame(columns=["OBX_ID"])
        with patch(
            "mosaiq_reporting.reports.physics_qa.pd.read_sql_query",
            side_effect=[overall, monthly, details],
        ) as query:
            build_physics_qa_report(sentinel.connection, PhysicsQAReportParameters())

        self.assertEqual(query.call_count, 3)
        for call in query.call_args_list:
            self.assertIn("o.OBD_ID = 60189", call.args[0])
            self.assertIn("r.View_OBD_ID = 53352", call.args[0])
        with self.assertRaises(TypeError):
            PhysicsQAReportParameters(question_id=1)
        with self.assertRaises(TypeError):
            PhysicsQAReportParameters(physics_qa_view_id=1)

    def test_all_queries_filter_inclusive_date_range(self) -> None:
        for start, end, end_exclusive in (
            (date(2026, 12, 31), date(2026, 12, 31), "2027-01-01"),
            (date(2026, 7, 1), date(2026, 7, 31), "2026-08-01"),
        ):
            with self.subTest(start=start, end=end):
                overall = pd.DataFrame(columns=["Answer_ID", "Answer_Text", "Count"])
                monthly = pd.DataFrame(
                    columns=["Year", "Month", "Answer_ID", "Answer_Text", "Count"]
                )
                with patch(
                    "mosaiq_reporting.reports.physics_qa.pd.read_sql_query",
                    side_effect=[overall, monthly, pd.DataFrame()],
                ) as query:
                    build_physics_qa_report(
                        sentinel.connection,
                        PhysicsQAReportParameters(start_date=start, end_date=end),
                    )

                self.assertEqual(query.call_count, 3)
                for call in query.call_args_list:
                    self.assertIn(f"r.Obs_DtTm >= '{start.isoformat()}'", call.args[0])
                    self.assertIn(f"r.Obs_DtTm < '{end_exclusive}'", call.args[0])

    def test_reversed_date_range_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "End date"):
            PhysicsQAReportParameters(
                start_date=date(2026, 8, 1), end_date=date(2026, 7, 31)
            )

    def test_maximum_end_date_does_not_overflow(self) -> None:
        with patch(
            "mosaiq_reporting.reports.physics_qa.pd.read_sql_query",
            side_effect=[
                pd.DataFrame(columns=["Answer_ID", "Answer_Text", "Count"]),
                pd.DataFrame(columns=["Year", "Month", "Answer_ID", "Answer_Text", "Count"]),
                pd.DataFrame(),
            ],
        ) as query:
            build_physics_qa_report(
                sentinel.connection,
                PhysicsQAReportParameters(start_date=date.max, end_date=date.max),
            )
        self.assertEqual(query.call_count, 3)
        for call in query.call_args_list:
            self.assertIn("r.Obs_DtTm >= '9999-12-31'", call.args[0])
            self.assertNotIn("r.Obs_DtTm <", call.args[0])


if __name__ == "__main__":
    unittest.main()
