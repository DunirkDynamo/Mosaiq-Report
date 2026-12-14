# Architecture

## Repository Layout

```text
Mosaiq-Report/
├── .github/workflows/
├── docs/
├── mkdocs.yml
├── pyproject.toml
├── requirements.txt
└── src/mosaiq_reporting/
    ├── __init__.py
    ├── app.py
    ├── build.py
    ├── build_app.py
    ├── cli.py
    ├── config.py
    ├── connection.py
    ├── pyinstaller_entry.py
    ├── reports/
    │   ├── __init__.py
    │   ├── date_diagnostics.py
    │   └── physics_qa.py
    └── scripts/
        ├── __init__.py
        ├── get_dates_Obs_60189.py
        └── phys_qa_reports.py
```

## Core Components

- `config.py`: typed database configuration model with environment variable loading.
- `connection.py`: connection lifecycle management for `pyodbc`.
- `reports/physics_qa.py`: SQL query + export logic for the Physics QA report.
- `cli.py`: command-line report entrypoint.
- `app.py`: PySide6 GUI script launcher with per-script JSON default entries.
- `build.py`: shared PyInstaller build logic and terminal build command entrypoint.
- `build_app.py`: PySide6 build launcher app that can auto-build on open.
- `pyinstaller_entry.py`: executable entry shim used by PyInstaller.
- `reports/date_diagnostics.py`: SQL query + export logic for date diagnostics output.
- JSON spec storage: `%APPDATA%/mosaiq-reporting/json-spec-storage/`
  - `active/`: current per-script defaults (`<script>.json`)
  - `archive/`: pre-edit backups (`<script>_<suffix>.json`)

## Data Flow

1. In the GUI, user selects a script from the dropdown.
2. Script defaults load from `active/<script>.json` when present; otherwise built-in defaults are used.
3. User edits dynamic entry fields and runs the selected script.
4. `MosaiqDatabaseConfig` resolves connection settings.
5. `MosaiqConnection` opens a SQL Server connection.
6. Script-specific report builders run SQL queries and produce pandas DataFrames.
7. Export helpers write timestamped CSV/XLSX outputs.
8. When defaults are updated, the prior active JSON is archived as `<script>_<suffix>.json`.

## Legacy Scripts

- `scripts/phys_qa_reports.py`: compatibility wrapper that delegates to the CLI.
- `scripts/get_dates_Obs_60189.py`: retained exploratory diagnostic script.
