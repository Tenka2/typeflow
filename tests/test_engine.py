"""Unit tests for the GUI-free typing engine."""

from __future__ import annotations

import unittest

from typeflow.engine import FLASH_SECONDS, KeyResult, TypingSession


class TypingSessionTests(unittest.TestCase):
    def test_empty_text_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            TypingSession("")

    def test_initial_stats(self) -> None:
        session = TypingSession("abc")
        stats = session.stats(now=123.0)
        self.assertEqual(stats.elapsed, 0.0)
        self.assertEqual(stats.wpm, 0.0)
        self.assertEqual(stats.accuracy, 100.0)
        self.assertEqual(stats.errors, 0)
        self.assertEqual(stats.progress, 0.0)
        self.assertFalse(stats.finished)

    def test_correct_typing_advances(self) -> None:
        session = TypingSession("abc")
        self.assertIs(session.press("a", now=10.0), KeyResult.CORRECT)
        self.assertEqual(session.index, 1)
        self.assertEqual(session.started_at, 10.0)
        self.assertEqual(session.errors, 0)
        self.assertEqual(session.current_char, "b")

    def test_wrong_key_does_not_advance(self) -> None:
        session = TypingSession("abc")
        session.press("a", now=10.0)
        self.assertIs(session.press("x", now=10.5), KeyResult.WRONG)
        self.assertEqual(session.index, 1)
        self.assertEqual(session.errors, 1)
        self.assertEqual(session.flash_index, 1)
        self.assertAlmostEqual(session.flash_until, 10.5 + FLASH_SECONDS)

    def test_wrong_flash_expires_after_one_second(self) -> None:
        session = TypingSession("abc")
        session.press("x", now=50.0)
        self.assertFalse(session.clear_expired_flash(now=50.9))
        self.assertIsNotNone(session.flash_index)
        self.assertTrue(session.clear_expired_flash(now=51.0))
        self.assertIsNone(session.flash_index)
        self.assertFalse(session.is_flashing)

    def test_non_latin_key_is_reported_as_layout_issue(self) -> None:
        session = TypingSession("abc")
        self.assertIs(session.press("п", now=10.0), KeyResult.LAYOUT)
        self.assertEqual(session.index, 0)
        self.assertEqual(session.total_keystrokes, 0)
        self.assertIsNone(session.started_at)

    def test_control_characters_are_ignored(self) -> None:
        session = TypingSession("abc")
        self.assertIs(session.press("\n", now=10.0), KeyResult.IGNORED)
        self.assertIs(session.press("\t", now=10.0), KeyResult.IGNORED)
        self.assertEqual(session.total_keystrokes, 0)

    def test_backspace_moves_back(self) -> None:
        session = TypingSession("abc")
        session.press("a", now=0.0)
        session.press("b", now=0.0)
        self.assertEqual(session.index, 2)
        self.assertTrue(session.backspace())
        self.assertEqual(session.index, 1)
        self.assertTrue(session.backspace())
        self.assertEqual(session.index, 0)
        self.assertFalse(session.backspace())

    def test_backspace_clears_flash(self) -> None:
        session = TypingSession("abc")
        session.press("a", now=0.0)
        session.press("x", now=0.0)
        self.assertIsNotNone(session.flash_index)
        self.assertTrue(session.backspace())
        self.assertIsNone(session.flash_index)

    def test_finishing_freezes_the_timer(self) -> None:
        session = TypingSession("hi")
        session.press("h", now=100.0)
        self.assertIs(session.press("i", now=102.0), KeyResult.FINISHED)
        self.assertTrue(session.finished)
        self.assertEqual(session.finished_at, 102.0)
        self.assertEqual(session.stats(now=999.0).elapsed, 2.0)
        self.assertEqual(session.stats(now=999.0).progress, 1.0)
        self.assertIs(session.press("x", now=1000.0), KeyResult.IGNORED)
        self.assertFalse(session.backspace())

    def test_wpm_uses_net_typed_characters(self) -> None:
        session = TypingSession("a" * 50)
        for index in range(50):
            now = index * (60.0 / 49.0)
            session.press("a", now=now)
        stats = session.stats(now=60.0)
        self.assertAlmostEqual(stats.elapsed, 60.0, places=6)
        self.assertAlmostEqual(stats.wpm, 10.0, places=6)
        self.assertEqual(stats.accuracy, 100.0)

    def test_accuracy_counts_all_keypresses(self) -> None:
        session = TypingSession("abc")
        session.press("a", now=0.0)
        session.press("x", now=0.0)
        session.press("b", now=0.0)
        stats = session.stats(now=1.0)
        self.assertAlmostEqual(stats.accuracy, 200.0 / 3.0)
        self.assertEqual(stats.errors, 1)
        self.assertEqual(session.correct_keystrokes, 2)
        self.assertEqual(session.total_keystrokes, 3)

    def test_spaces_are_part_of_the_text(self) -> None:
        session = TypingSession("a b")
        self.assertIs(session.press("a", now=0.0), KeyResult.CORRECT)
        self.assertIs(session.press(" ", now=0.0), KeyResult.CORRECT)
        self.assertIs(session.press("b", now=0.0), KeyResult.FINISHED)
        self.assertTrue(session.finished)


if __name__ == "__main__":
    unittest.main()
