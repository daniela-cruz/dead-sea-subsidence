
"""
Centralized path management for source and frozen execution.

Separates bundled application resources from writable
runtime data and analysis outputs.

Supports normal Python execution and applications packaged
with PyInstaller.
"""

import sys
import shutil

from pathlib import Path


def get_base_dir() -> Path:
    """Return the directory used for writable runtime files."""

    if getattr(sys, "frozen", False):

        # In a frozen application, sys.executable points
        # to the executable rather than the Python interpreter.
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parent


def get_resource_dir() -> Path:
    """Return the directory containing application resources."""

    # PyInstaller sets __file__ relative to the bundled
    # application directory, including in onefile mode.
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
RESOURCE_DIR = get_resource_dir()

DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

RESOURCE_DATA_DIR = RESOURCE_DIR / "data"


def ensure_directories() -> None:
    """Create writable directories and initialize input data."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    initialize_bundled_data()


def initialize_bundled_data() -> None:
    """Copy bundled input data when it is not already present."""

    source = RESOURCE_DATA_DIR / "timeseries.csv"
    destination = DATA_DIR / "timeseries.csv"

    # Never overwrite an existing runtime input file.
    # This preserves user modifications between sessions.
    if destination.exists():
        return

    if not source.is_file():
        raise FileNotFoundError(
            f"Required input resource not found: {source}"
        )

    shutil.copy2(source, destination)
