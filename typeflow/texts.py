"""Built-in English practice texts.

Keep them plain ASCII: every character in these strings is something the
user can type on a standard US/UK keyboard, and avoiding curly quotes means
the on-screen text always matches what the trainer expects.
"""

from __future__ import annotations

import random

TEXTS: tuple[str, ...] = (
    "The secret to faster typing is not speed. It is rhythm. Find a pace you "
    "can repeat without tension, and the speed will follow on its own. Keep "
    "your eyes on the screen and let your hands do the work.",
    "Practice does not make perfect. Perfect practice makes perfect. Slow down, "
    "keep your eyes on the screen, and let your fingers learn the way. A calm "
    "hand is a fast hand, so breathe and stay relaxed.",
    "Every mistake is a small lesson. Do not stop to scold yourself. Correct "
    "it, keep your rhythm, and move on to the next word. The goal is progress, "
    "not perfection, so treat each error as useful feedback.",
    "Good typing feels like music. Each key is a note, each word a phrase, and "
    "the whole sentence is a melody you play without thinking. Let the rhythm "
    "carry you through the text and enjoy the sound of your own progress.",
    "Small daily sessions beat one long marathon. Fifteen focused minutes a day "
    "will change your hands more than three tired hours on a Sunday. Show up, "
    "breathe, and begin again. Consistency is the quiet secret of every skill.",
    "Accuracy comes first, speed comes second. A fast typist who makes errors "
    "has to stop and fix them, so the careful hand often wins the race. Type "
    "well, and the speed will arrive on its own without any extra effort.",
    "Do not look down at the keyboard. Your fingers already know where the keys "
    "are. Give them a chance to remember, and they will surprise you. Trust the "
    "process, keep your gaze forward, and let muscle memory do its quiet work.",
    "Rest your fingers on the home row and keep your wrists light. The keyboard "
    "is a tool, not an enemy. Relax your shoulders, unclench your jaw, and let "
    "the words flow through your hands at a steady and comfortable pace.",
    "The quick brown fox jumps over the lazy dog while a calm wizard hums a "
    "quiet tune. Pack my box with five dozen liquor jugs, then sit back and "
    "admire a job well done. Every letter you practice makes the next one easier.",
    "Speed is a side effect of confidence, and confidence grows from repetition. "
    "Type the same sentence until it feels easy. Then type it once more, slowly, "
    "and notice how far you have come since the very first attempt.",
)


def random_text(exclude: str | None = None) -> str:
    """Return a random practice text, never the one in ``exclude``."""
    choices = [text for text in TEXTS if text != exclude] or list(TEXTS)
    return random.choice(choices)
