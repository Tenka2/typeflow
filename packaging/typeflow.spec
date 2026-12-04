# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller recipe for the native TypeFlow builds."""

import sys
from pathlib import Path

ROOT = Path(SPECPATH).resolve().parent
ICON = ROOT / "assets" / "typeflow.ico"

a = Analysis(
    [str(ROOT / "run_typeflow.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[],
    hiddenimports=["typeflow.app"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe_options = {}
if sys.platform == "win32" and ICON.exists():
    exe_options["icon"] = str(ICON)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="TypeFlow",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    **exe_options,
)
