"""Entrypoint shim used by PyInstaller for GUI releases."""

from mosaiq_reporting.app import main


if __name__ == "__main__":
    main()
