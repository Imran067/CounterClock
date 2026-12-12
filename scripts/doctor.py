#!/usr/bin/env python3
"""Read-only, standard-library inspection of the local CounterCheck build kit."""
from __future__ import annotations

import importlib.metadata
import platform
import shutil
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    print("CounterCheck local setup inspection")
    print(f"Project: {root}")
    print(f"Platform: {platform.platform()}")
    print(f"Python: {platform.python_version()} ({sys.executable})")
    if sys.version_info[:2] != (3, 12):
        print("NOTE: Core application targets Python 3.12. This inspection can run separately.")
    for command in ("codex", "git", "uv", "node", "npm"):
        found = shutil.which(command)
        print(f"{command}: {found or 'not on PATH (install/use only if needed)'}")
    print("Core installed package metadata (does not prove import compatibility):")
    for package in ("numpy", "pandas", "scipy", "scikit-learn", "lightgbm", "streamlit"):
        try:
            version = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            version = "not installed in this interpreter"
        print(f"  {package}: {version}")
    print(f"Main lock exists: {(root / 'uv.lock').is_file()}")
    print(f"Real data directory exists: {(root / 'data/raw/obd').is_dir()}")
    print(f"Application CLI source exists: {(root / 'src/countercheck/cli.py').is_file()}")
    print("No installation, network request, benchmark, or application validation was performed.")
    print("Next: read README.md, then launch Codex with MASTER_PROMPT.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
