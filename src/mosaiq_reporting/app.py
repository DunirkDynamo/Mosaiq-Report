"""PySide6 GUI application for launching MOSAIQ reporting scripts."""

from __future__ import annotations

import json
import os
import re
import shutil
from datetime import date
from pathlib import Path
from typing import Callable

import pyodbc
from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QGuiApplication, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QInputDialog,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from mosaiq_reporting.config import MosaiqDatabaseConfig
from mosaiq_reporting.connection import MosaiqConnection
from mosaiq_reporting.reports.date_diagnostics import (
    DateDiagnosticsParameters,
    build_date_diagnostics,
    export_date_diagnostics,
)
from mosaiq_reporting.reports.physics_qa import (
    PhysicsQAReportParameters,
    build_physics_qa_report,
    export_physics_qa_report,
)


class ScriptDefinition:
    """Describes one runnable script target for the GUI launcher."""

    def __init__(
        self,
        key: str,
        display_name: str,
        field_defaults: dict[str, str],
        runner: Callable[[dict[str, str]], dict[str, Path]],
    ) -> None:
        """Initializes script metadata.

        Args:
            key: Unique script key used for defaults filename mapping.
            display_name: Human-readable selector label.
            field_defaults: Default form values for script inputs.
            runner: Callable that executes the script and returns output paths.
        """
        self.key = key
        self.display_name = display_name
        self.field_defaults = field_defaults
        self.runner = runner


FIELD_LABELS = {
    "driver": "ODBC Driver",
    "server": "SQL Server",
    "database": "Database",
    "cutoff_date": "Cutoff Date (YYYY-MM-DD)",
    "question_id": "Question ID",
    "view_id": "View ID",
    "sample_size": "Sample Size",
    "output_dir": "Output Folder",
}


def _physics_runner(values: dict[str, str]) -> dict[str, Path]:
    """Runs the Physics QA report flow from form values."""
    params = PhysicsQAReportParameters(
        cutoff_date=date.fromisoformat(values["cutoff_date"]),
        question_id=int(values["question_id"]),
        physics_qa_view_id=int(values["view_id"]),
    )
    config = MosaiqDatabaseConfig(
        driver=values["driver"],
        server=values["server"],
        database=values["database"],
    )
    with MosaiqConnection(config) as connection:
        report_data = build_physics_qa_report(connection, params)
        return export_physics_qa_report(report_data, Path(values["output_dir"]))


def _date_diagnostics_runner(values: dict[str, str]) -> dict[str, Path]:
    """Runs the date diagnostics script flow from form values."""
    params = DateDiagnosticsParameters(
        question_id=int(values["question_id"]),
        view_id=int(values["view_id"]),
        sample_size=int(values["sample_size"]),
    )
    config = MosaiqDatabaseConfig(
        driver=values["driver"],
        server=values["server"],
        database=values["database"],
    )
    with MosaiqConnection(config) as connection:
        diagnostics_data = build_date_diagnostics(connection, params)
        return export_date_diagnostics(diagnostics_data, Path(values["output_dir"]))


class PhysicsQAReportApp(QMainWindow):
    """Collects script inputs and runs configured report scripts from a GUI."""

    def __init__(self) -> None:
        """Initializes and renders app controls."""
        super().__init__()
        self.setWindowTitle("MOSAIQ Script Launcher")
        self.resize(1120, 780)
        self.setMinimumSize(980, 680)

        defaults = MosaiqDatabaseConfig.from_env()
        self.script_definitions = self._build_script_definitions(defaults)
        self.script_selector = QComboBox()
        for definition in self.script_definitions:
            self.script_selector.addItem(definition.display_name, definition.key)

        self.form_entries: dict[str, QLineEdit] = {}
        self.form_layout = QFormLayout()

        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("themeCombo")
        self.theme_combo.addItems(["Auto", "Dark", "Light"])
        self.theme_combo.currentTextChanged.connect(self._apply_theme)

        self.defaults_status_label = QLabel("")
        self.defaults_status_label.setObjectName("defaultsStatus")

        self.create_defaults_button = QPushButton("Create Default Entries")
        self.create_defaults_button.clicked.connect(self._create_default_entries)
        self.update_defaults_button = QPushButton("Update Default Entries")
        self.update_defaults_button.clicked.connect(self._update_default_entries)

        self.output_browse_button = QPushButton("Browse Output Folder")
        self.output_browse_button.clicked.connect(self._browse_output_folder)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusText")

        self._build_layout()
        self.script_selector.currentIndexChanged.connect(self._on_script_changed)
        self._on_script_changed()
        self._apply_theme(self.theme_combo.currentText())

    def _build_layout(self) -> None:
        """Builds the full window layout and widgets."""
        root = QWidget()
        self.setCentralWidget(root)
        outer_layout = QVBoxLayout(root)
        outer_layout.setContentsMargins(24, 20, 24, 20)
        outer_layout.setSpacing(16)

        hero_card = self._create_card("heroCard")
        hero_layout = QVBoxLayout(hero_card)
        hero_layout.setContentsMargins(22, 18, 22, 18)
        title_row = QHBoxLayout()
        title = QLabel("MOSAIQ | SCRIPT LAUNCHER")
        title.setObjectName("heroTitle")
        title_row.addWidget(title)
        title_row.addStretch(1)
        title_row.addWidget(QLabel("Theme:"))
        title_row.addWidget(self.theme_combo)
        hero_layout.addLayout(title_row)
        outer_layout.addWidget(hero_card)

        form_card = self._create_card("formCard")
        form_card_layout = QVBoxLayout(form_card)
        form_card_layout.setContentsMargins(20, 16, 20, 16)

        script_row = QHBoxLayout()
        script_label = QLabel("Script")
        script_label.setMinimumWidth(140)
        script_row.addWidget(script_label)
        script_row.addWidget(self.script_selector, 1)
        form_card_layout.addLayout(script_row)

        default_actions = QHBoxLayout()
        default_actions.addWidget(self.create_defaults_button)
        default_actions.addWidget(self.update_defaults_button)
        default_actions.addStretch(1)
        default_actions.addWidget(self.defaults_status_label)
        form_card_layout.addLayout(default_actions)
        form_card_layout.addLayout(self.form_layout)

        outer_layout.addWidget(form_card)

        action_card = self._create_card("actionCard")
        action_layout = QHBoxLayout(action_card)
        action_layout.setContentsMargins(20, 14, 20, 14)

        generate_button = QPushButton("Run Selected Script")
        generate_button.setObjectName("primaryButton")
        generate_button.clicked.connect(self._run_selected_script)
        quit_button = QPushButton("Quit")
        quit_button.clicked.connect(self.close)

        action_layout.addWidget(self.output_browse_button)
        action_layout.addStretch(1)
        action_layout.addWidget(self.status_label)
        action_layout.addStretch(1)
        action_layout.addWidget(generate_button)
        action_layout.addWidget(quit_button)
        outer_layout.addWidget(action_card)

    def _build_script_definitions(
        self,
        db_defaults: MosaiqDatabaseConfig,
    ) -> list[ScriptDefinition]:
        """Builds script selector options with default input values."""
        base_defaults = {
            "driver": db_defaults.driver,
            "server": db_defaults.server,
            "database": db_defaults.database,
            "output_dir": str(Path.cwd()),
        }

        return [
            ScriptDefinition(
                key="physics_qa_report",
                display_name="Tally Subsequent Treatment Types (8. Phys QA)",
                field_defaults={
                    **base_defaults,
                    "cutoff_date": "2026-07-01",
                    "question_id": "60189",
                    "view_id": "53352",
                },
                runner=_physics_runner,
            ),
            ScriptDefinition(
                key="date_diagnostics",
                display_name="Date Diagnostics Export",
                field_defaults={
                    **base_defaults,
                    "question_id": "60189",
                    "view_id": "53352",
                    "sample_size": "50",
                },
                runner=_date_diagnostics_runner,
            ),
        ]

    def _current_script_definition(self) -> ScriptDefinition:
        """Returns the currently selected script definition."""
        script_key = self.script_selector.currentData()
        for definition in self.script_definitions:
            if definition.key == script_key:
                return definition
        raise ValueError(f"Unknown script key: {script_key}")

    def _defaults_directory(self) -> Path:
        """Returns the root folder used for JSON spec storage."""
        appdata = Path(os.getenv("APPDATA", str(Path.home())))
        directory = appdata / "mosaiq-reporting" / "json-spec-storage"
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def _active_defaults_directory(self) -> Path:
        """Returns the folder containing active defaults JSON files."""
        directory = self._defaults_directory() / "active"
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def _archive_defaults_directory(self) -> Path:
        """Returns the folder containing archived defaults JSON files."""
        directory = self._defaults_directory() / "archive"
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def _defaults_file_path(self, script_key: str) -> Path:
        """Returns the defaults file path for a script key."""
        return self._active_defaults_directory() / f"{script_key}.json"

    def _archive_file_path(self, script_key: str, suffix: str) -> Path:
        """Returns archive file path for a script key and suffix."""
        return self._archive_defaults_directory() / f"{script_key}_{suffix}.json"

    def _load_script_defaults(self, script_key: str) -> dict[str, str] | None:
        """Loads script defaults from JSON, if a file exists."""
        defaults_file = self._defaults_file_path(script_key)
        if not defaults_file.exists():
            return None

        with defaults_file.open("r", encoding="utf-8") as file:
            raw_data = json.load(file)

        if not isinstance(raw_data, dict):
            raise ValueError(
                f"Defaults file is invalid JSON object: {defaults_file}"
            )
        return {key: str(value) for key, value in raw_data.items()}

    def _save_script_defaults(self, script_key: str, values: dict[str, str]) -> Path:
        """Writes current values into the script defaults JSON file."""
        defaults_file = self._defaults_file_path(script_key)
        with defaults_file.open("w", encoding="utf-8") as file:
            json.dump(values, file, indent=2)
        return defaults_file

    def _prompt_archive_suffix(self, script_key: str) -> str | None:
        """Prompts for archive suffix used when backing up edited defaults.

        Args:
            script_key: Script key being updated.

        Returns:
            User-provided suffix, or None if cancelled.
        """
        suggested = date.today().isoformat()
        suffix, accepted = QInputDialog.getText(
            self,
            "Archive backup suffix",
            (
                "Enter archive suffix for the pre-edit backup file.\n"
                f"Archive filename: {script_key}_<suffix>.json"
            ),
            text=suggested,
        )
        if not accepted:
            return None

        cleaned = suffix.strip()
        if cleaned == "":
            QMessageBox.critical(
                self,
                "Invalid suffix",
                "Archive suffix cannot be empty.",
            )
            return None
        if re.search(r'[\\/:*?"<>|]', cleaned):
            QMessageBox.critical(
                self,
                "Invalid suffix",
                "Archive suffix contains characters not allowed in file names.",
            )
            return None
        return cleaned

    def _clear_form(self) -> None:
        """Removes all current dynamic form rows."""
        while self.form_layout.rowCount() > 0:
            self.form_layout.removeRow(0)
        self.form_entries.clear()

    def _set_form_entries(self, values: dict[str, str]) -> None:
        """Renders dynamic text inputs for key/value defaults."""
        self._clear_form()
        for key, value in values.items():
            label_text = FIELD_LABELS.get(key, key.replace("_", " ").title())
            line_edit = QLineEdit(value)
            self.form_layout.addRow(label_text, line_edit)
            self.form_entries[key] = line_edit

    def _collect_form_values(self) -> dict[str, str]:
        """Collects stripped text values from all dynamic entry fields."""
        return {key: field.text().strip() for key, field in self.form_entries.items()}

    def _on_script_changed(self) -> None:
        """Loads script defaults and updates dynamic controls."""
        definition = self._current_script_definition()
        defaults_file = self._defaults_file_path(definition.key)

        try:
            stored_values = self._load_script_defaults(definition.key)
        except (ValueError, json.JSONDecodeError, OSError) as exc:
            QMessageBox.critical(self, "Defaults file error", str(exc))
            stored_values = None

        if stored_values is None:
            active_values = dict(definition.field_defaults)
            self.create_defaults_button.setEnabled(True)
            self.update_defaults_button.setEnabled(False)
            self.defaults_status_label.setText(
                f"No defaults file yet ({defaults_file.name})"
            )
        else:
            active_values = {
                **definition.field_defaults,
                **stored_values,
            }
            self.create_defaults_button.setEnabled(False)
            self.update_defaults_button.setEnabled(True)
            self.defaults_status_label.setText(
                f"Loaded defaults from {defaults_file.name}"
            )

        self._set_form_entries(active_values)

    def _create_card(self, object_name: str) -> QFrame:
        """Creates a common framed card widget with fixed object name.

        Args:
            object_name: QSS object name used for targeted styling.

        Returns:
            Newly configured frame.
        """
        card = QFrame()
        card.setObjectName(object_name)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        return card

    def _is_dark_platform_palette(self) -> bool:
        """Returns whether the current platform/system palette is dark."""
        palette = QGuiApplication.palette()
        return palette.color(QPalette.Window).lightness() < 128

    def _apply_theme(self, selected: str) -> None:
        """Applies the selected visual theme to the entire application.

        Args:
            selected: One of Auto, Dark, or Light.
        """
        if selected == "Auto":
            is_dark = self._is_dark_platform_palette()
        else:
            is_dark = selected == "Dark"

        if is_dark:
            colors = {
                "window_bg": "#080d1a",
                "panel_bg": "#0f1729",
                "panel_alt": "#111f36",
                "line": "#2b3d63",
                "text": "#dfe8ff",
                "muted": "#9eb2d8",
                "accent": "#36dcff",
                "accent2": "#b857ff",
                "success": "#37efc6",
                "input_bg": "#0c1426",
                "button_bg": "#182744",
                "button_hover": "#22355b",
            }
        else:
            colors = {
                "window_bg": "#f2f6ff",
                "panel_bg": "#ffffff",
                "panel_alt": "#edf3ff",
                "line": "#c8d6f1",
                "text": "#102043",
                "muted": "#486190",
                "accent": "#007eb8",
                "accent2": "#6d3bd6",
                "success": "#138d72",
                "input_bg": "#f7faff",
                "button_bg": "#deebff",
                "button_hover": "#cfe2ff",
            }

        self.setStyleSheet(
            f"""
            QMainWindow {{
                background-color: {colors["window_bg"]};
            }}
            QFrame#heroCard, QFrame#formCard, QFrame#actionCard {{
                background-color: {colors["panel_bg"]};
                border: 1px solid {colors["line"]};
                border-radius: 14px;
            }}
            QFrame#heroCard {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 {colors["panel_bg"]},
                    stop: 0.6 {colors["panel_alt"]},
                    stop: 1 {colors["panel_bg"]}
                );
            }}
            QLabel {{
                color: {colors["text"]};
            }}
            QLabel#heroTitle {{
                font-size: 34px;
                font-weight: 800;
                color: {colors["text"]};
            }}
            QLabel#heroSubtitle {{
                color: {colors["success"]};
                font-size: 14px;
                letter-spacing: 0.8px;
            }}
            QLabel#statusText {{
                color: {colors["accent"]};
                font-weight: 600;
            }}
            QLabel#defaultsStatus {{
                color: {colors["muted"]};
                font-size: 12px;
            }}
            QLineEdit, QComboBox {{
                background-color: {colors["input_bg"]};
                color: {colors["text"]};
                border: 1px solid {colors["line"]};
                border-radius: 8px;
                padding: 8px 10px;
                selection-background-color: {colors["accent2"]};
            }}
            QComboBox#themeCombo {{
                min-width: 110px;
                font-weight: 600;
            }}
            QComboBox QAbstractItemView {{
                background-color: {colors["panel_bg"]};
                color: {colors["text"]};
                border: 1px solid {colors["line"]};
                selection-background-color: {colors["accent2"]};
                selection-color: #ffffff;
            }}
            QPushButton {{
                background-color: {colors["button_bg"]};
                color: {colors["text"]};
                border: 1px solid {colors["line"]};
                border-radius: 10px;
                padding: 8px 14px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {colors["button_hover"]};
            }}
            QPushButton#primaryButton {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {colors["accent"]},
                    stop: 1 {colors["accent2"]}
                );
                color: #ffffff;
                border: none;
            }}
            """
        )

    def _browse_output_folder(self) -> None:
        """Prompts for an output directory and stores it in the form value."""
        output_entry = self.form_entries.get("output_dir")
        if output_entry is None:
            QMessageBox.critical(
                self,
                "Missing output field",
                "The selected script does not define an output_dir field.",
            )
            return

        chosen = QFileDialog.getExistingDirectory(
            self,
            "Choose output folder",
            output_entry.text().strip() or str(Path.cwd()),
        )
        if chosen:
            output_entry.setText(chosen)

    def _create_default_entries(self) -> None:
        """Creates a new defaults JSON file for the selected script."""
        definition = self._current_script_definition()
        defaults_file = self._defaults_file_path(definition.key)
        if defaults_file.exists():
            QMessageBox.critical(
                self,
                "Defaults already exist",
                f"Defaults file already exists: {defaults_file}",
            )
            return

        values = self._collect_form_values()
        try:
            saved_path = self._save_script_defaults(definition.key, values)
        except OSError as exc:
            QMessageBox.critical(self, "Failed to write defaults", str(exc))
            return

        self.create_defaults_button.setEnabled(False)
        self.update_defaults_button.setEnabled(True)
        self.defaults_status_label.setText(f"Created defaults: {saved_path.name}")
        QMessageBox.information(
            self,
            "Defaults created",
            f"Created default entries file:\n{saved_path}",
        )

    def _update_default_entries(self) -> None:
        """Updates an existing defaults JSON file for the selected script."""
        definition = self._current_script_definition()
        defaults_file = self._defaults_file_path(definition.key)
        if not defaults_file.exists():
            QMessageBox.critical(
                self,
                "Defaults missing",
                f"No defaults file exists yet: {defaults_file}",
            )
            return

        suffix = self._prompt_archive_suffix(definition.key)
        if suffix is None:
            return

        archive_file = self._archive_file_path(definition.key, suffix)
        if archive_file.exists():
            QMessageBox.critical(
                self,
                "Archive already exists",
                f"Archive file already exists: {archive_file}",
            )
            return

        try:
            shutil.copy2(defaults_file, archive_file)
        except OSError as exc:
            QMessageBox.critical(self, "Failed to archive defaults", str(exc))
            return

        values = self._collect_form_values()
        try:
            saved_path = self._save_script_defaults(definition.key, values)
        except OSError as exc:
            QMessageBox.critical(self, "Failed to update defaults", str(exc))
            return

        self.defaults_status_label.setText(f"Updated defaults: {saved_path.name}")
        QMessageBox.information(
            self,
            "Defaults updated",
            (
                "Updated default entries file:\n"
                f"{saved_path}\n\nArchived previous version:\n{archive_file}"
            ),
        )

    def _run_selected_script(self) -> None:
        """Validates form data, runs the selected script, and shows outputs."""
        definition = self._current_script_definition()
        values = self._collect_form_values()
        if any(value == "" for value in values.values()):
            QMessageBox.critical(
                self,
                "Invalid input",
                "All entry fields must be populated before running a script.",
            )
            return

        self.status_label.setText(f"Running: {definition.display_name}")
        QApplication.setOverrideCursor(QCursor(Qt.WaitCursor))
        try:
            exports = definition.runner(values)
        except ValueError as exc:
            QMessageBox.critical(self, "Invalid input", str(exc))
            self.status_label.setText("Failed")
            return
        except (pyodbc.Error, OSError) as exc:
            QMessageBox.critical(self, "Script execution failed", str(exc))
            self.status_label.setText("Failed")
            return
        finally:
            QApplication.restoreOverrideCursor()

        self.status_label.setText("Completed")
        export_message = "\n".join(f"{name}: {path}" for name, path in exports.items())
        QMessageBox.information(
            self,
            f"{definition.display_name} completed",
            export_message,
        )


def main() -> None:
    """Starts the desktop GUI application."""
    app = QApplication.instance() or QApplication([])
    window = PhysicsQAReportApp()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
