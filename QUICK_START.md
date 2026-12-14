# Quick Start: Run the GUI

This guide walks you through installing and launching the MOSAIQ Reporting GUI from the command line.

## 1) Open a terminal in the repository

From PowerShell:

```powershell
cd C:\GitHub\Mosaiq-Report
```

## 2) (Recommended) Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 3) Install the package

```powershell
pip install .
```

## 4) (Optional) Set MOSAIQ connection environment variables

If needed for your environment:

```powershell
$env:MOSAIQ_DRIVER = "SQL Server"
$env:MOSAIQ_SERVER = "OHICPRPTSQL01"
$env:MOSAIQ_DATABASE = "MOSAIQ"
$env:MOSAIQ_TRUSTED_CONNECTION = "yes"
```

If using SQL authentication:

```powershell
$env:MOSAIQ_USERNAME = "your_username"
$env:MOSAIQ_PASSWORD = "your_password"
```

## 5) Launch the GUI

```powershell
mosaiq-report-gui
```

The app window lets you enter report parameters, pick an output folder, and generate CSV/XLSX report files.

The GUI is built with PySide6 Essentials and supports Auto, Light, and Dark themes.
Start by selecting a script from the dropdown, then use:
- **Create Default Entries** when no defaults file exists yet.
- **Update Default Entries** after editing values for an existing defaults file.
- On update, you will be prompted for an archive suffix (default is today’s date).  
  The pre-edit JSON is copied to archive before the active file is overwritten.

Defaults JSON storage uses:
- `%APPDATA%\mosaiq-reporting\json-spec-storage\active` for current files (`script_name.json`)
- `%APPDATA%\mosaiq-reporting\json-spec-storage\archive` for backups (`script_name_<suffix>.json`)

## Troubleshooting

- If `mosaiq-report-gui` is not recognized, activate your virtual environment and run:

  ```powershell
  python -m pip install .
  ```

- If you get connection errors, verify server/database values and authentication settings.

## Optional: Build the Executable Locally

From the same terminal:

```powershell
mosaiq-build --name mosaiq-report-gui --dist-dir dist
```

Or open the build launcher app (auto-builds on open):

```powershell
mosaiq-build-app
```
