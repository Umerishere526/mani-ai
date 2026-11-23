# ABOUTME: Whether a link's earlier point is something the person said, by the words they used. Plain code, no model;
# ABOUTME: the turn records only yes or no in its trace and never changes the reply.

from __future__ import annotations

from mani.chat.evidence import found_in


def said_before(earlier: str, theirs: list[str]) -> bool:
    """True when one of their messages holds at least half of the earlier point's content words."""
    return any(found_in(earlier, message) for message in theirs)
