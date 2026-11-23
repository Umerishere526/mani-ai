# ABOUTME: The stock phrases code looks for in a reply before it is sent, and the note that asks the model to replace
# ABOUTME: only the phrase found, with its draft in front of it. Built from the stock lines the 2026-11-23 reviews counted.

from __future__ import annotations

import re

# Each pattern is a kind of line said to everyone, which means nothing to this person: "That's a heavy thing to
# carry", "a lot to carry", "would wear anyone down". The reviews of 2026-11-23 counted up to eleven in one
# conversation, though the prompt named them.
STOCK = [re.compile(pattern, re.IGNORECASE) for pattern in (
    r"\bthat'?s a (?:hard|heavy|rough|tough|lonely|frustrating|difficult|painful) "
    r"(?:one|thing|pair|place|spot|way|combination|stretch|road)\b[^.?!]*",
    r"\b(?:a lot|heavy|a heavy thing|a hard thing|too much) to (?:carry|hold|sit with|be holding)\b[^.?!]*",
    r"\b(?:would|could) (?:get|wear|weigh|hang over|leave) anyone\b[^.?!]*",
    r"\bput that in your mouth\b",
)]


def stock_phrase(text: str) -> str | None:
    """The first stock phrase in the reply, as written there, or None."""
    for pattern in STOCK:
        if found := pattern.search(text):
            return found.group(0).strip()
    return None


def edit_note(draft: str, phrase: str) -> str:
    """What the model is told to get the same reply back with only the stock phrase replaced."""
    return (f'Your draft reply was: "{draft}" It uses "{phrase}", a line said to everyone, which means nothing to '
            "this person. Replace only that phrase with plain words about what they actually said, or drop it; keep "
            "every other word and every other field the same: the same action, stage, safety and notes.")
