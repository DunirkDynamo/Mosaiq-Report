"""Tests for dialog contrast when the application and system themes differ."""

import unittest
from unittest.mock import patch

from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QApplication, QInputDialog, QLabel, QMessageBox

from mosaiq_reporting.app import PhysicsQAReportApp


def contrast_ratio(first: QColor, second: QColor) -> float:
    """Calculates the contrast ratio of two colors."""
    def luminance(color: QColor) -> float:
        channels = (color.redF(), color.greenF(), color.blueF())
        linear = (
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in channels
        )
        return sum(weight * value for weight, value in zip((0.2126, 0.7152, 0.0722), linear))

    light, dark = sorted((luminance(first), luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


class DialogThemeTests(unittest.TestCase):
    """Verify dialog text stays readable when theme choices differ."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])
        cls.original_palette = cls.app.palette()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.app.setPalette(cls.original_palette)

    def test_dialog_text_contrasts_with_background(self) -> None:
        for theme, system_background in (("Dark", "#ffffff"), ("Light", "#000000")):
            with self.subTest(theme=theme):
                palette = QPalette(self.original_palette)
                palette.setColor(QPalette.Window, QColor(system_background))
                palette.setColor(
                    QPalette.WindowText,
                    QColor("#000000" if theme == "Dark" else "#ffffff"),
                )
                self.app.setPalette(palette)
                with patch.object(PhysicsQAReportApp, "_on_script_changed"):
                    window = PhysicsQAReportApp()
                window._apply_theme(theme)

                message = QMessageBox(
                    QMessageBox.Information, "Test", "Visible text", parent=window
                )
                prompt = QInputDialog(window)
                prompt.setLabelText("Visible text")
                for dialog in (message, prompt):
                    with self.subTest(dialog=type(dialog).__name__):
                        dialog.show()
                        self.app.processEvents()
                        label = next(
                            label for label in dialog.findChildren(QLabel)
                            if label.text() == "Visible text"
                        )
                        self.assertGreaterEqual(
                            contrast_ratio(
                                label.palette().color(QPalette.WindowText),
                                dialog.palette().color(QPalette.Window),
                            ),
                            4.5,
                        )
                        dialog.close()
                window.close()


if __name__ == "__main__":
    unittest.main()
