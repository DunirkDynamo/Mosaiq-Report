"""Entrypoint shim used by PyInstaller for GUI executable packaging."""

from mosaiq_reporting.app import main


if __name__ == "__main__":
    main()
