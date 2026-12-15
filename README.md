# MOSAIQ Reporting

MOSAIQ Reporting is a Python package and desktop launcher for running MOSAIQ
reporting scripts from SQL Server data.

## Features

- Reusable package APIs for report generation.
- Command-line app for batch/report automation.
- Desktop PySide6 GUI script launcher for staff who prefer a form-based workflow.
- Per-script JSON defaults that can be created and updated in the GUI.
- Active/archive JSON spec storage with backup prompts before overwriting defaults.
- Legacy helper scripts retained under `mosaiq_reporting.scripts`.

## Installation

```bash
pip install .
```

For docs and release tooling:

```bash
pip install ".[dev]"
```

## Quick Start

### CLI

```bash
mosaiq-report --start-date 2026-07-01 --end-date 2026-12-31 --output-dir .
```

### GUI

```bash
mosaiq-report-gui
```

In the GUI:

- Choose a script from the dropdown.
- Fill in script-specific fields that load dynamically.
- Use **Create Default Entries** to create a defaults JSON file.
- Use **Update Default Entries** to save edits (with pre-edit archive backup).

## Building the Executable

The executable is built in three ways:

1. **Git tag release build (GitHub Actions)**  
   Triggered only by tags matching `v*.*.*` (for example `v1.2.3`).
2. **Terminal build command (local)**  
   Run:
   ```bash
   mosaiq-build --name mosaiq-report-gui --dist-dir dist
   ```
3. **Build launcher app (local)**  
   Run:
   ```bash
   mosaiq-build-app
   ```
   Opening this app automatically starts one build and also provides a button to build again.

## Configuration

Connection settings can be supplied through environment variables:

- `MOSAIQ_DRIVER`
- `MOSAIQ_SERVER`
- `MOSAIQ_DATABASE`
- `MOSAIQ_TRUSTED_CONNECTION`
- `MOSAIQ_USERNAME`
- `MOSAIQ_PASSWORD`

CLI flags can override driver/server/database for a single run.

## JSON Defaults Storage

The GUI stores per-script defaults under:

- `%APPDATA%\mosaiq-reporting\json-spec-storage\active`
- `%APPDATA%\mosaiq-reporting\json-spec-storage\archive`

Active files are stored as `<script_key>.json`.  
Archived pre-edit backups are stored as `<script_key>_<suffix>.json`.

## Development

- Source package: `src/mosaiq_reporting`
- Documentation site source: `docs/`
- GitHub Actions:
  - `.github/workflows/release.yml`: tag-triggered executable builds + release assets
  - `.github/workflows/docs.yml`: documentation publishing to GitHub Pages

## Version Tags for Executable Releases

Executable builds are triggered by git tags in `v*.*.*` format only, for example:

```bash
git tag v1.2.3
git push origin v1.2.3
```
