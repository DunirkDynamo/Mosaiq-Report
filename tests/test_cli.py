"""Tests for report CLI date arguments."""

import unittest
from contextlib import redirect_stderr
from datetime import date
from io import StringIO
from unittest.mock import patch

from mosaiq_reporting.cli import _parse_args


class DateArgumentsTests(unittest.TestCase):
    """Verify date ranges supplied on the command line."""

    def test_parses_start_and_end_dates(self) -> None:
        with patch(
            "sys.argv",
            ["mosaiq-report", "--start-date", "2026-08-01", "--end-date", "2026-08-31"],
        ):
            args = _parse_args()
        self.assertEqual(args.start_date, date(2026, 8, 1))
        self.assertEqual(args.end_date, date(2026, 8, 31))

    def test_reversed_range_is_rejected(self) -> None:
        stderr = StringIO()
        with (
            patch(
                "sys.argv",
                ["mosaiq-report", "--start-date", "2026-09-01", "--end-date", "2026-08-31"],
            ),
            redirect_stderr(stderr),
            self.assertRaises(SystemExit) as error,
        ):
            _parse_args()
        self.assertEqual(error.exception.code, 2)
        self.assertIn("end date must be on or after start date", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
