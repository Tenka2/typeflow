"""Sanity checks for the practice texts."""

from __future__ import annotations

import unittest

from typeflow import texts


class TextTests(unittest.TestCase):
    def test_there_are_several_texts(self) -> None:
        self.assertGreaterEqual(len(texts.TEXTS), 5)

    def test_texts_are_plain_ascii(self) -> None:
        for text in texts.TEXTS:
            self.assertTrue(text.isascii(), text)
            self.assertTrue(text.strip(), text)

    def test_texts_are_reasonable_length(self) -> None:
        for text in texts.TEXTS:
            self.assertGreaterEqual(len(text), 120, text)
            self.assertLessEqual(len(text), 320, text)

    def test_every_text_is_unique(self) -> None:
        self.assertEqual(len(texts.TEXTS), len(set(texts.TEXTS)))

    def test_random_text_can_exclude_the_current_one(self) -> None:
        current = texts.TEXTS[0]
        for _ in range(30):
            self.assertNotEqual(texts.random_text(exclude=current), current)


if __name__ == "__main__":
    unittest.main()
