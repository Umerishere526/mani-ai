# ABOUTME: Whether what the planner keeps as the person's words is really in the message it names, by the words they used.
# ABOUTME: Plain code, no model: an entry that names the wrong message or holds text they never wrote is not kept.

from __future__ import annotations

import math
import re

from mani.chat.plan import Said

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


def found_in(text: str, message: str) -> bool:
    """True when the message holds at least half of the text's content words."""
    wanted = _content_words(text)
    if not wanted:
        return False
    return len(wanted & _content_words(message)) >= math.ceil(len(wanted) / 2)


def kept(entries: list[Said], theirs: list[str], first_id: int) -> tuple[list[dict], dict[int, int]]:
    """The entries found in the message each names, with ids from `first_id` in order, and a map from the id the planner
    was told to expect for each entry to the id it was kept under; an entry not kept has no id."""
    kept_entries: list[dict] = []
    ids: dict[int, int] = {}
    for position, entry in enumerate(entries):
        if not 1 <= entry.message <= len(theirs) or not found_in(entry.text, theirs[entry.message - 1]):
            continue
        new_id = first_id + len(kept_entries)
        ids[first_id + position] = new_id
        kept_entries.append({"id": new_id, "message": entry.message, "text": entry.text, "restates": entry.restates})
    return kept_entries, ids


def _content_words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower().replace("’", "'")) if len(w) >= _CONTENT_LETTERS and w not in _COMMON}
