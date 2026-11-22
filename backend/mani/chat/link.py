# ABOUTME: Whether a link's earlier point is something the person said, by the words they used. Plain code, no model;
# ABOUTME: the turn records only yes or no in its trace and never changes the reply.

from __future__ import annotations

import math
import re

_WORD = re.compile(r"[a-z']+")
# Words this long carry what a point is about; shorter ones ("the", "was", "her") match anything.
_CONTENT_LETTERS = 4
# Long words that are in nearly every message and say nothing about the point.
_COMMON = frozenset({
    "they", "them", "their", "theirs", "they're", "i've", "i'm", "you're", "she's", "he's", "it's", "that's",
    "have", "has", "been", "being", "were", "would", "could", "should", "will", "does", "doing", "done", "said",
    "that", "this", "these", "those", "there", "then", "than", "what", "when", "where", "which", "while", "with",
    "from", "into", "about", "just", "really", "very", "much", "more", "some", "even", "also", "only", "still",
    "like", "feel", "felt", "feels", "know", "think", "thing", "things", "never", "always", "because", "your",
})


def said_before(earlier: str, theirs: list[str]) -> bool:
    """True when one of their messages holds at least half of the earlier point's content words."""
    wanted = _content_words(earlier)
    if not wanted:
        return False
    needed = math.ceil(len(wanted) / 2)
    return any(len(wanted & _content_words(message)) >= needed for message in theirs)


def _content_words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower().replace("’", "'")) if len(w) >= _CONTENT_LETTERS and w not in _COMMON}
