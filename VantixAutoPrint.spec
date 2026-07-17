# -*- mode: python ; coding: utf-8 -*-
# Dual output (run from project root: pyinstaller VantixAutoPrint.spec):
#   dist/VantixAutoPrint-Portable.exe  — single-file build
#   dist/VantixAutoPrint/              — one-folder build (exe inside this directory)
# Distinct EXE `name` values avoid PyInstaller workpath collisions between targets.

from pathlib import Path

project_root = Path(SPECPATH)
app_icon = project_root / "assets" / "app.ico"

datas = [(str(project_root / "assets"), "assets")]

sumatra = project_root / "tools" / "SumatraPDF.exe"
if sumatra.is_file():
    datas.append((str(sumatra), "tools"))

hiddenimports = [
    "win32api",
    "win32com",
    "win32com.client",
    "win32timezone",
    "pywintypes",
    "pythoncom",
]

block_cipher = None

a = Analysis(
    [str(project_root / "main.py")],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# One-folder build: dist/VantixAutoPrint/VantixAutoPrint.exe + dependencies
exe_onedir = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="VantixAutoPrint",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon=str(app_icon),
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe_onedir,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="VantixAutoPrint",
)

# Single-file build: dist/VantixAutoPrint-Portable.exe
exe_onefile = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="VantixAutoPrint-Portable",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,
    icon=str(app_icon),
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
