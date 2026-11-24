# ABOUTME: The British spellings that reached the person in the live chat, made American before a reply is sent.
# ABOUTME: An explicit list built from the 2026-11-23 reviews, never a rule on word endings.

from __future__ import annotations

import re

# British spellings that reached the person in the live chat, and their American forms. An explicit list, never a rule
# on word endings: promise, exercise, advise and enterprise are right as they are.
_AMERICAN = {
    "criticise": "criticize", "realise": "realize", "recognise": "recognize", "organise": "organize",
    "minimise": "minimize", "maximise": "maximize", "apologise": "apologize", "summarise": "summarize",
    "emphasise": "emphasize", "prioritise": "prioritize", "analyse": "analyze", "favour": "favor",
    "behaviour": "behavior", "colour": "color", "honour": "honor", "neighbour": "neighbor", "labour": "labor",
    "judgement": "judgment", "centre": "center", "centred": "centered", "grey": "gray",
}
_BRITISH = re.compile(
    r"\b(" + "|".join(sorted(_AMERICAN, key=len, reverse=True)) + r")(s|d|r|ing|ed|ite|ites|al|ly)?\b", re.IGNORECASE)


def americanize(text: str) -> str:
    """The reply with each British spelling in the list made American, its case kept."""
    def swap(found: re.Match) -> str:
        word, ending = found.group(1), found.group(2) or ""
        base = _AMERICAN[word.lower()]
        out = base + ending.lower()
        if word.isupper() and len(word) > 1:
            return out.upper()
        return out[0].upper() + out[1:] if word[0].isupper() else out
    return _BRITISH.sub(swap, text)
