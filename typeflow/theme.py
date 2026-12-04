"""Colours and font helpers for the dark Tkinter UI."""

from __future__ import annotations

from collections.abc import Iterable

# ---------------------------------------------------------------- palette
BG = "#0b0f15"          # window background
PANEL = "#10151d"       # text card
PANEL_RAISED = "#151b24"
BORDER = "#1d2532"
DIVIDER = "#1a212c"

FG = "#e8ebf0"          # primary UI text
MUTED = "#75808f"       # captions, hints
FAINT = "#4b5565"       # decorative dots

TEXT_PENDING = "#5b6472"   # the grey wall of untyped text
TEXT_TYPED = "#ffd35c"     # correctly typed characters (yellow)
TEXT_WRONG = "#ff5f6d"     # mistyped character (red)
WRONG_BG = "#2a1318"
CURRENT_BG = "#1d2635"     # block behind the next character

ACCENT = "#ffd35c"
ACCENT_DARK = "#12151c"
ACCENT_HOVER = "#ffe08a"

STATUS_BG = "#0e131a"
STATUS_FG = "#788394"
WARN_BG = "#241d0f"
WARN_FG = "#ffc857"
WARN_DIM = "#b99a56"
ERROR_BG = "#2a1418"
ERROR_FG = "#ff8b94"

BUTTON_BG = "#1c2431"
BUTTON_HOVER = "#26303f"

RESULT_BG = "#0d121a"
RESULT_BORDER = "#2b3547"

# ---------------------------------------------------------------- fonts
MONO_FONTS = (
    "JetBrains Mono",
    "JetBrains Mono NL",
    "Cascadia Mono",
    "Fira Code",
    "Source Code Pro",
    "DejaVu Sans Mono",
    "Noto Sans Mono",
    "Consolas",
    "Menlo",
    "Courier New",
)

SANS_FONTS = (
    "Inter",
    "SF Pro Display",
    "Segoe UI",
    "Noto Sans",
    "DejaVu Sans",
    "Helvetica",
    "Arial",
)


def pick_font(families: Iterable[str], candidates: Iterable[str]) -> str:
    """Pick the first installed font family, falling back to the first name."""
    installed = set(families)
    for name in candidates:
        if name in installed:
            return name
    return next(iter(candidates), "TkDefaultFont")
