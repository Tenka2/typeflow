"""A small end-to-end smoke test for the Tkinter layer.

It is skipped automatically when Tkinter or a display is not available, so the
normal unit-test run stays headless-friendly.
"""

from __future__ import annotations

import os
import sys
import unittest
from types import SimpleNamespace

try:
    import tkinter as tk

    from typeflow.app import TypeFlowApp
except Exception as exc:  # pragma: no cover - depends on the host
    tk = None  # type: ignore[assignment]
    TypeFlowApp = None  # type: ignore[assignment]
    TK_IMPORT_ERROR = exc
else:
    TK_IMPORT_ERROR = None


def _has_display() -> bool:
    if sys.platform.startswith(("win", "darwin")):
        return True
    return bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


@unittest.skipUnless(tk is not None, f"Tkinter is unavailable: {TK_IMPORT_ERROR}")
@unittest.skipUnless(_has_display(), "no graphical display available")
class AppSmokeTests(unittest.TestCase):
    def setUp(self) -> None:
        try:
            self.root = tk.Tk()  # type: ignore[union-attr]
        except Exception as exc:  # pragma: no cover - depends on the host
            self.skipTest(f"cannot open a Tk window: {exc}")
        self.app = TypeFlowApp(self.root, text="abc")
        self.root.update_idletasks()

    def tearDown(self) -> None:
        try:
            self.app.close()
        except Exception:
            pass

    def _press(self, char: str, keysym: str | None = None) -> None:
        event = SimpleNamespace(char=char, keysym=keysym or char)
        self.app._on_key(event)
        self.root.update_idletasks()

    def test_typing_colours_and_completion_overlay(self) -> None:
        self.assertEqual(self.app.session.text, "abc")
        self.assertFalse(self.app.session.started)

        self._press("a")
        self.assertEqual(self.app.session.index, 1)
        self.assertTrue(self.app.session.started)
        self.assertEqual(self.app.status_badge.cget("text"), "EN")

        self._press("x")
        self.assertEqual(self.app.session.errors, 1)
        self.assertEqual(self.app.session.index, 1)

        self._press("b")
        self._press("c")
        self.assertTrue(self.app.session.finished)
        self.assertEqual(self.app.result.winfo_manager(), "place")

        self._press("\t", keysym="Tab")
        self.assertFalse(self.app.session.finished)
        self.assertEqual(self.app.result.winfo_manager(), "")

    def test_backspace_and_restart(self) -> None:
        self._press("a")
        self._press("b")
        self.assertEqual(self.app.session.index, 2)
        self._press("\b", keysym="BackSpace")
        self.assertEqual(self.app.session.index, 1)

        old_text = self.app.session.text
        self._press("\x1b", keysym="Escape")
        self.assertEqual(self.app.session.text, old_text)
        self.assertEqual(self.app.session.index, 0)

    def test_cyrillic_key_does_not_count_as_an_error(self) -> None:
        self._press("п")
        self.assertEqual(self.app.session.errors, 0)
        self.assertEqual(self.app.session.total_keystrokes, 0)
        self.assertEqual(self.app.status_badge.cget("text"), "!")


if __name__ == "__main__":
    unittest.main()
