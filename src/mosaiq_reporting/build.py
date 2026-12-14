"""Executable build helpers and CLI for packaging the GUI app."""

from __future__ import annotations

import argparse
from pathlib import Path

from mosaiq_reporting import pyinstaller_entry


def build_gui_executable(
    app_name: str = "mosaiq-report-gui",
    dist_dir: Path | None = None,
) -> Path:
    """Builds the GUI executable using PyInstaller.

    Args:
        app_name: Executable base filename.
        dist_dir: Optional output directory for built executable.

    Returns:
        Path to the generated executable.
    """
    try:
        from PyInstaller.__main__ import run as pyinstaller_run
    except ImportError as exc:
        raise RuntimeError(
            "PyInstaller is not installed. Run: pip install pyinstaller"
        ) from exc

    output_dir = dist_dir or (Path.cwd() / "dist")
    output_dir.mkdir(parents=True, exist_ok=True)

    entry_script = Path(pyinstaller_entry.__file__).resolve()
    pyinstaller_args = [
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onefile",
        "--name",
        app_name,
        "--distpath",
        str(output_dir),
        str(entry_script),
    ]

    pyinstaller_run(pyinstaller_args)

    executable_path = output_dir / f"{app_name}.exe"
    if not executable_path.exists():
        raise FileNotFoundError(
            f"Build completed but executable was not found at {executable_path}"
        )
    return executable_path


def _parse_args() -> argparse.Namespace:
    """Parses command-line arguments for local executable builds."""
    parser = argparse.ArgumentParser(description="Build MOSAIQ GUI executable.")
    parser.add_argument(
        "--name",
        default="mosaiq-report-gui",
        help="Executable filename without extension.",
    )
    parser.add_argument(
        "--dist-dir",
        type=Path,
        default=Path.cwd() / "dist",
        help="Output directory for built executable.",
    )
    return parser.parse_args()


def main() -> int:
    """Runs the local executable build command.

    Returns:
        Process exit code.
    """
    args = _parse_args()
    executable_path = build_gui_executable(
        app_name=args.name,
        dist_dir=args.dist_dir,
    )
    print(f"Executable build completed: {executable_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
