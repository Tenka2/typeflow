#!/usr/bin/env python3
"""PyInstaller entry point.

Running ``typeflow/__main__.py`` directly from a frozen bundle does not always
give the module its package context, so the build uses this small top-level
launcher instead.
"""

from __future__ import annotations

from typeflow.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
