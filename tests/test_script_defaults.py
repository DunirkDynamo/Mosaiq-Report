"""Tests for script defaults shown in the launcher."""

import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from mosaiq_reporting.app import PhysicsQAReportApp, _physics_runner


class ScriptDefaultsTests(unittest.TestCase):
    """Verify legacy defaults cannot make fixed IDs editable."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_old_id_fields_are_not_shown_or_saved(self) -> None:
        old_defaults = {
            "question_id": "1",
            "view_id": "2",
            "server": "saved-server",
        }
        with (
            patch.object(PhysicsQAReportApp, "_defaults_file_path", return_value=Path("defaults.json")),
            patch.object(PhysicsQAReportApp, "_load_script_defaults", return_value=old_defaults),
        ):
            window = PhysicsQAReportApp()

        values = window._collect_form_values()
        self.assertNotIn("question_id", values)
        self.assertNotIn("view_id", values)
        self.assertEqual(values["server"], "saved-server")
        window.close()

    def test_old_cutoff_becomes_start_date(self) -> None:
        old_defaults = {"cutoff_date": "2026-08-12", "server": "saved-server"}
        with (
            patch.object(PhysicsQAReportApp, "_defaults_file_path", return_value=Path("defaults.json")),
            patch.object(PhysicsQAReportApp, "_load_script_defaults", return_value=old_defaults),
        ):
            window = PhysicsQAReportApp()

        values = window._collect_form_values()
        self.assertNotIn("cutoff_date", values)
        self.assertEqual(values["start_date"], "2026-08-12")
        self.assertEqual(values["end_date"], date.today().isoformat())
        self.assertEqual(values["server"], "saved-server")
        window.close()

    def test_new_start_date_takes_precedence_over_old_cutoff(self) -> None:
        defaults = {
            "cutoff_date": "2026-08-12",
            "start_date": "2026-09-01",
            "end_date": "2026-09-30",
        }
        with (
            patch.object(PhysicsQAReportApp, "_defaults_file_path", return_value=Path("defaults.json")),
            patch.object(PhysicsQAReportApp, "_load_script_defaults", return_value=defaults),
        ):
            window = PhysicsQAReportApp()

        values = window._collect_form_values()
        self.assertNotIn("cutoff_date", values)
        self.assertEqual(values["start_date"], "2026-09-01")
        self.assertEqual(values["end_date"], "2026-09-30")
        window.close()

    def test_runner_passes_dates_to_report(self) -> None:
        values = {
            "start_date": "2026-09-01",
            "end_date": "2026-09-30",
            "driver": "driver",
            "server": "server",
            "database": "database",
            "output_dir": ".",
        }
        with (
            patch("mosaiq_reporting.app.MosaiqConnection"),
            patch("mosaiq_reporting.app.build_physics_qa_report") as build,
            patch("mosaiq_reporting.app.export_physics_qa_report"),
        ):
            _physics_runner(values)
        params = build.call_args.args[1]
        self.assertEqual(params.start_date, date(2026, 9, 1))
        self.assertEqual(params.end_date, date(2026, 9, 30))


if __name__ == "__main__":
    unittest.main()
