"""Simple desktop launcher that triggers executable builds."""

from __future__ import annotations

from PySide6.QtCore import QTimer
from PySide6.QtGui import QCursor
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from mosaiq_reporting.build import build_gui_executable


class BuildLauncherWindow(QMainWindow):
    """Build launcher window that can auto-build when opened."""

    def __init__(self) -> None:
        """Initializes and renders build launcher controls."""
        super().__init__()
        self.setWindowTitle("MOSAIQ Build Launcher")
        self.resize(540, 220)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        self.status_label = QLabel("Preparing build...")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        build_button = QPushButton("Build Executable")
        build_button.clicked.connect(self._run_build)
        layout.addWidget(build_button)

        info_label = QLabel(
            "This launcher automatically starts one build when opened."
        )
        info_label.setWordWrap(True)
        layout.addWidget(info_label)

        QTimer.singleShot(0, self._run_build)

    def _run_build(self) -> None:
        """Runs executable packaging and shows success/failure details."""
        self.status_label.setText("Building executable...")
        QApplication.setOverrideCursor(QCursor(Qt.WaitCursor))
        try:
            executable_path = build_gui_executable()
        except Exception as exc:
            self.status_label.setText("Build failed.")
            QMessageBox.critical(self, "Build failed", str(exc))
            return
        finally:
            QApplication.restoreOverrideCursor()

        self.status_label.setText(f"Build completed: {executable_path}")
        QMessageBox.information(
            self,
            "Build completed",
            f"Executable created at:\n{executable_path}",
        )


def main() -> None:
    """Starts the build launcher desktop application."""
    app = QApplication.instance() or QApplication([])
    window = BuildLauncherWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
