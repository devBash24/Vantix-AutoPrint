#!/usr/bin/env python3
"""
Build Vantix AutoPrint with PyInstaller.

Modes:
  onedir   — dist/VantixAutoPrint/ (folder + exe + dependencies)
  onefile  — dist/VantixAutoPrint-Portable.exe (single executable)
  all      — both outputs (uses VantixAutoPrint.spec, same as build.bat / build.ps1)

Run from anywhere; paths are resolved from this script's directory.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = ROOT / "VantixAutoPrint.spec"
REQ_BUILD = ROOT / "requirements-build.txt"
MAIN = ROOT / "main.py"
APP_ICON = ROOT / "assets" / "app.ico"


def _pip_install() -> None:
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(REQ_BUILD)],
        check=True,
        cwd=ROOT,
    )


def _clean() -> None:
    for name in ("build", "dist"):
        p = ROOT / name
        if p.is_dir():
            shutil.rmtree(p)


def _pyinstaller_base_cmd() -> list[str]:
    sep = os.pathsep
    cmd: list[str] = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--windowed",
        "--paths",
        str(ROOT),
        "--add-data",
        f"{ROOT / 'assets'}{sep}assets",
        "--icon",
        str(APP_ICON),
        "--hidden-import",
        "win32api",
        "--hidden-import",
        "win32com",
        "--hidden-import",
        "win32com.client",
        "--hidden-import",
        "win32timezone",
        "--hidden-import",
        "pywintypes",
        "--hidden-import",
        "pythoncom",
    ]
    sumatra = ROOT / "tools" / "SumatraPDF.exe"
    if sumatra.is_file():
        cmd += ["--add-data", f"{sumatra}{sep}tools"]
    return cmd


def _run_onedir() -> None:
    cmd = _pyinstaller_base_cmd()
    cmd += ["--name", "VantixAutoPrint", str(MAIN)]
    subprocess.run(cmd, check=True, cwd=ROOT)


def _run_onefile() -> None:
    cmd = _pyinstaller_base_cmd()
    cmd += ["--onefile", "--name", "VantixAutoPrint-Portable", str(MAIN)]
    subprocess.run(cmd, check=True, cwd=ROOT)


def _run_spec_all() -> None:
    if not SPEC.is_file():
        raise FileNotFoundError(f"Missing spec file: {SPEC}")
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", str(SPEC)]
    subprocess.run(cmd, check=True, cwd=ROOT)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Vantix AutoPrint (PyInstaller).")
    parser.add_argument(
        "mode",
        nargs="?",
        default="all",
        choices=("all", "onedir", "onefile"),
        help="Build target (default: all).",
    )
    parser.add_argument(
        "--no-install",
        action="store_true",
        help="Skip pip install -r requirements-build.txt",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove build/ and dist/ before building",
    )
    args = parser.parse_args()

    if not MAIN.is_file():
        print(f"error: entry script not found: {MAIN}", file=sys.stderr)
        return 1

    if args.clean:
        _clean()

    if not args.no_install:
        _pip_install()

    if args.mode == "all":
        _run_spec_all()
    elif args.mode == "onedir":
        _run_onedir()
    else:
        _run_onefile()

    print("Done.")
    if args.mode in ("all", "onefile"):
        print(f"  One-file:   {ROOT / 'dist' / 'VantixAutoPrint-Portable.exe'}")
    if args.mode in ("all", "onedir"):
        print(f"  One-folder: {ROOT / 'dist' / 'VantixAutoPrint' / 'VantixAutoPrint.exe'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
