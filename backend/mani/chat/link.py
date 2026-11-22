# ABOUTME: Whether a link's earlier point is something the person said, by the words they used. Plain code, no model;
# ABOUTME: the turn records only yes or no in its trace and never changes the reply.

from __future__ import annotations

import math
import re

_WORD = re.compile(r"[a-z']+")
# Words this long carry what a point is about; shorter ones ("the", "was", "her") match anything.
_CONTENT_LETTERS = 4


def said_before(earlier: str, theirs: list[str]) -> bool:
    """True when one of their messages holds at least half of the earlier point's content words."""
    wanted = _content_words(earlier)
    if not wanted:
        return False
    needed = math.ceil(len(wanted) / 2)
    return any(len(wanted & _content_words(message)) >= needed for message in theirs)


def _content_words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower().replace("’", "'")) if len(w) >= _CONTENT_LETTERS}
