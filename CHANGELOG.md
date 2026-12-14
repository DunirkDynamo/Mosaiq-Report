# Changelog

All notable changes to this project will be documented in this file.

## 2026-12-14

Initial release of **MOSAIQ Reporting**.

### Summary

- Structured the repository as a proper Python package with `pyproject.toml`.
- Added reusable report modules and a CLI entrypoint for scripted usage.
- Built a PySide6 Essentials desktop GUI for non-coder workflows.
- Implemented script selection with dynamic input forms per script.
- Added per-script JSON default configuration management with:
  - active defaults storage
  - archive backups for edited defaults using user-confirmed suffixes
- Preserved legacy scripts while refactoring shared logic into package modules.
- Added GitHub Actions for:
  - tagged Windows executable builds and release asset publishing
  - GitHub Pages documentation publishing
- Added MkDocs documentation scaffolding and Google-style docstring support.
