#!/usr/bin/env python3
"""Build a native TypeFlow executable and package it for release.

Run this on the target operating system: PyInstaller cannot cross-compile.
The GitHub Actions workflow runs it on both Windows and Linux runners.
"""

from __future__ import annotations

import io
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "packaging" / "typeflow.spec"
DIST = ROOT / "dist"
RELEASE = ROOT / "release"

sys.path.insert(0, str(ROOT))


def _target() -> str:
    if os.name == "nt":
        return "windows-x64"
    if sys.platform.startswith("linux"):
        machine = platform.machine().lower()
        arch = "x86_64" if machine in {"amd64", "x86_64"} else machine
        return f"linux-{arch}"
    raise SystemExit("Only Windows and Linux builds are supported.")


def _readme(target: str, version: str) -> str:
    if target.startswith("windows"):
        instructions = """\
1. Extract the archive.
2. Run TypeFlow.exe. Python is not required.

The executable is not code-signed, so Windows SmartScreen may show a warning.
Choose "More info" -> "Run anyway" if you trust the download.
"""
    else:
        instructions = """\
1. Extract the archive.
2. Make the binary executable and run it:

       chmod +x TypeFlow
       ./TypeFlow

Python is not required. A desktop session with the usual X11 libraries is.
"""
    return f"""\
TypeFlow {version}
{'=' * (len('TypeFlow ') + len(version))}

A calm, dark typing trainer for English.

{instructions}
Controls:
  Tab        new text
  Esc        restart the current text
  Backspace  move one character back
  Ctrl+Q     quit

Project: https://github.com/Tenka2/typeflow
License: MIT
"""


def _run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    try:
        import PyInstaller  # noqa: F401
    except ModuleNotFoundError:
        raise SystemExit(
            "PyInstaller is required. Install it with:\n"
            "  python -m pip install pyinstaller"
        )

    target = _target()

    if DIST.exists():
        shutil.rmtree(DIST)
    if RELEASE.exists():
        shutil.rmtree(RELEASE)
    RELEASE.mkdir(parents=True)

    _run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--clean",
            str(SPEC),
        ]
    )

    binary = DIST / ("TypeFlow.exe" if os.name == "nt" else "TypeFlow")
    if not binary.is_file():
        raise SystemExit(f"Build finished but {binary} is missing.")

    from typeflow import __version__

    readme = _readme(target, __version__)
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")

    if os.name == "nt":
        archive = RELEASE / f"TypeFlow-{target}.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            bundle.write(binary, arcname="TypeFlow.exe")
            bundle.writestr("README.txt", readme)
            bundle.writestr("LICENSE", license_text)
    else:
        archive = RELEASE / f"TypeFlow-{target}.tar.gz"
        with tarfile.open(archive, "w:gz") as bundle:
            info = bundle.gettarinfo(str(binary), arcname="TypeFlow")
            info.mode = 0o755
            with binary.open("rb") as handle:
                bundle.addfile(info, handle)
            for name, text in (("README.txt", readme), ("LICENSE", license_text)):
                data = text.encode("utf-8")
                item = tarfile.TarInfo(name)
                item.size = len(data)
                item.mode = 0o644
                bundle.addfile(item, io.BytesIO(data))

    size_mb = archive.stat().st_size / (1024 * 1024)
    print(f"\nCreated {archive.relative_to(ROOT)} ({size_mb:.1f} MiB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
