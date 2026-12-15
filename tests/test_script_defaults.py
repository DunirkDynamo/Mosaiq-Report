"""Tests for script defaults shown in the launcher."""

import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from mosaiq_reporting.app import PhysicsQAReportApp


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


if __name__ == "__main__":
    unittest.main()
