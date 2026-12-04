"""Best-effort detection of the active keyboard layout.

There is no portable API for this, so every platform gets a small heuristic.
``None`` simply means "I could not tell" - the UI then shows a generic hint
instead of a scary warning.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

_ENGLISH_XKB = {"us", "gb", "en"}
_ENGLISH_MAC_MARKERS = ("US", "ABC", "British", "Australian", "Canadian", "Irish")


def _windows_layout_is_english() -> bool | None:
    try:
        import ctypes

        hkl = ctypes.windll.user32.GetKeyboardLayout(0)  # type: ignore[attr-defined]
        langid = int(hkl) & 0xFFFF
        primary_language = langid & 0x3FF
        return primary_language == 0x09  # LANG_ENGLISH
    except Exception:
        return None


def _macos_layout_is_english() -> bool | None:
    try:
        result = subprocess.run(
            [
                "defaults",
                "read",
                "com.apple.HIToolbox",
                "AppleCurrentKeyboardLayoutInputSourceID",
            ],
            capture_output=True,
            text=True,
            timeout=1.0,
        )
    except Exception:
        return None
    if result.returncode != 0:
        return None
    value = result.stdout.strip()
    return any(marker in value for marker in _ENGLISH_MAC_MARKERS)


def _linux_layout_is_english() -> bool | None:
    # Wayland compositors and custom setups often export this.
    env_layout = os.environ.get("XKB_DEFAULT_LAYOUT", "").strip()
    if env_layout:
        first = env_layout.split(",")[0].strip().lower()
        if first:
            return first in _ENGLISH_XKB

    if not shutil.which("setxkbmap"):
        return None

    try:
        result = subprocess.run(
            ["setxkbmap", "-query"],
            capture_output=True,
            text=True,
            timeout=0.7,
        )
    except Exception:
        return None
    if result.returncode != 0:
        return None

    layouts = ""
    for line in result.stdout.splitlines():
        if line.lower().startswith("layout:"):
            layouts = line.split(":", 1)[1].strip()
            break
    if not layouts:
        return None
    first = layouts.split(",")[0].strip().lower()
    return first in _ENGLISH_XKB


def detect_english_layout() -> bool | None:
    """Return True/False when confident, otherwise None."""
    if sys.platform.startswith("win"):
        return _windows_layout_is_english()
    if sys.platform == "darwin":
        return _macos_layout_is_english()
    if sys.platform.startswith("linux"):
        return _linux_layout_is_english()
    return None
