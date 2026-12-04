"""Command-line entry point.

Kept separate from the Tkinter module so ``--help`` and ``--list-texts`` work
even on machines where Tk is not installed yet.
"""

from __future__ import annotations

import argparse
import sys

from . import texts


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="typeflow",
        description="A calm dark-theme trainer for fast English typing.",
    )
    parser.add_argument(
        "--text",
        type=int,
        metavar="N",
        help="practice the N-th built-in text (1-based) instead of a random one",
    )
    parser.add_argument(
        "--list-texts",
        action="store_true",
        help="print the built-in texts and exit",
    )
    return parser


def _print_tk_error(exc: BaseException) -> None:
    print("TypeFlow needs Python's Tkinter (Tk) bindings.", file=sys.stderr)
    print(f"Underlying error: {exc}", file=sys.stderr)
    print("", file=sys.stderr)
    print("Install Tk for your system, for example:", file=sys.stderr)
    print("  Arch Linux:    sudo pacman -S tk", file=sys.stderr)
    print("  Debian/Ubuntu: sudo apt install python3-tk", file=sys.stderr)
    print("  Fedora:        sudo dnf install python3-tkinter", file=sys.stderr)
    print("  macOS/Windows: reinstall Python from python.org", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_texts:
        for number, text in enumerate(texts.TEXTS, 1):
            preview = text if len(text) <= 78 else text[:75] + "..."
            print(f"{number:2d}. {preview}")
        return 0

    chosen = None
    if args.text is not None:
        if not 1 <= args.text <= len(texts.TEXTS):
            parser.error(f"--text must be between 1 and {len(texts.TEXTS)}")
        chosen = texts.TEXTS[args.text - 1]

    try:
        from .app import launch
    except ImportError as exc:  # pragma: no cover - depends on the host
        _print_tk_error(exc)
        return 1

    return launch(chosen)


if __name__ == "__main__":
    raise SystemExit(main())
