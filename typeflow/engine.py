"""Core typing-session logic.

This module is intentionally free of any GUI imports so the behaviour can be
unit-tested without a display.  The Tkinter front-end only reads the state
exposed here.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from enum import Enum, auto

#: How long a mistyped character stays red (seconds).
FLASH_SECONDS = 1.0


class KeyResult(Enum):
    """What happened after a printable key was pressed."""

    CORRECT = auto()
    WRONG = auto()
    FINISHED = auto()
    IGNORED = auto()
    LAYOUT = auto()


@dataclass(frozen=True)
class Stats:
    """A snapshot of the session, safe to render at any moment."""

    elapsed: float
    wpm: float
    accuracy: float
    errors: int
    correct_chars: int
    total_chars: int
    progress: float  # 0.0 .. 1.0
    finished: bool


class TypingSession:
    """Tracks progress through a single text.

    Only one text is active at a time.  Create a new session to restart.
    ``now`` can be injected in tests; in the app it defaults to
    ``time.perf_counter``.
    """

    def __init__(self, text: str) -> None:
        if not text:
            raise ValueError("text must not be empty")
        self.text = text
        self.index = 0  # index of the next character to type
        self.started_at: float | None = None
        self.finished_at: float | None = None
        self.total_keystrokes = 0
        self.correct_keystrokes = 0
        self.errors = 0
        self.flash_index: int | None = None
        self.flash_until: float | None = None

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    @property
    def started(self) -> bool:
        return self.started_at is not None

    @property
    def finished(self) -> bool:
        return self.finished_at is not None

    @property
    def current_char(self) -> str | None:
        if self.finished:
            return None
        return self.text[self.index]

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def press(self, char: str, now: float | None = None) -> KeyResult:
        """Process one typed character.

        Wrong characters do not advance the cursor: the expected character
        flashes red and the user has to correct it.  Non-ASCII printable
        characters are reported as ``LAYOUT`` so the UI can warn about the
        keyboard layout without ruining the user's accuracy.
        """
        if now is None:
            now = time.perf_counter()

        if self.finished:
            return KeyResult.IGNORED

        # Control keys, dead keys, etc. are not part of the text.
        if not char or not char.isprintable():
            return KeyResult.IGNORED

        # Cyrillic / Greek / etc. almost always means "wrong layout".
        if not char.isascii():
            return KeyResult.LAYOUT

        if self.started_at is None:
            self.started_at = now

        self.total_keystrokes += 1
        expected = self.text[self.index]

        if char == expected:
            self.index += 1
            self.correct_keystrokes += 1
            self.flash_index = None
            self.flash_until = None
            if self.index == len(self.text):
                self.finished_at = now
                return KeyResult.FINISHED
            return KeyResult.CORRECT

        self.errors += 1
        self.flash_index = self.index
        self.flash_until = now + FLASH_SECONDS
        return KeyResult.WRONG

    def backspace(self) -> bool:
        """Move one character back.  Returns True when something changed."""
        if self.finished or self.index == 0:
            return False
        self.index -= 1
        self.flash_index = None
        self.flash_until = None
        return True

    def clear_expired_flash(self, now: float | None = None) -> bool:
        """Drop the red flash once its second has elapsed."""
        if now is None:
            now = time.perf_counter()
        if (
            self.flash_index is not None
            and self.flash_until is not None
            and now >= self.flash_until
        ):
            self.flash_index = None
            self.flash_until = None
            return True
        return False

    @property
    def is_flashing(self) -> bool:
        return self.flash_index is not None

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def stats(self, now: float | None = None) -> Stats:
        if now is None:
            now = time.perf_counter()

        if self.started_at is None:
            elapsed = 0.0
        elif self.finished_at is not None:
            elapsed = self.finished_at - self.started_at
        else:
            elapsed = max(0.0, now - self.started_at)

        minutes = elapsed / 60.0
        wpm = (self.index / 5.0) / minutes if minutes > 0 else 0.0
        accuracy = (
            self.correct_keystrokes / self.total_keystrokes * 100.0
            if self.total_keystrokes
            else 100.0
        )
        progress = self.index / len(self.text)

        return Stats(
            elapsed=elapsed,
            wpm=wpm,
            accuracy=accuracy,
            errors=self.errors,
            correct_chars=self.index,
            total_chars=len(self.text),
            progress=progress,
            finished=self.finished,
        )
