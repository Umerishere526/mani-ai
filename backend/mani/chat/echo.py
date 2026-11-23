# ABOUTME: Whether a reply hands the person's own words back to them: a copied run of their words, or a "So…" or an
# ABOUTME: "it's not X, it's Y" built on them. Plain code, no model; the runner asks once more when it finds one.

from __future__ import annotations

import re

# A run this long, copied from one of their messages, is their words handed back, not a word or two in common.
COPIED_RUN = 6
# A "So…" or an "it's not X, it's Y" built on this many of their words in a row is a retelling.
FRAMED_RUN = 3

_WORD = re.compile(r"[a-z0-9']+")
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_CONTRAST = re.compile(r"\b(it's not|it isn't|not)\b.*\b(it's|but)\b")


def handed_back(text: str, theirs: list[str], *, framed: bool = True) -> str | None:
    """The words of theirs the reply hands back, or None when it says things in its own words. `framed=False` checks
    only a copied run: inside a set a "So…" paraphrase and a contrast are how the stages work (2026-11-23)."""
    their_words = [_words(message) for message in theirs]
    if copied := _shared_run(_words(text), their_words, COPIED_RUN):
        return copied
    if not framed:
        return None
    for sentence in _SENTENCE_END.split(text.strip()):
        words = _words(sentence)
        framed = (sentence.lstrip().lower().startswith(("so ", "so,")) and len(words) > 1 or
                  _CONTRAST.search(" ".join(words)))
        if framed and (copied := _shared_run(words, their_words, FRAMED_RUN)):
            return copied
    return None


def rewrite_note(copied: str) -> str:
    """What the second ask is told, after the conversation and the facts."""
    return (f'Your draft said their own words back to them: "{copied}". Write the reply again without saying back '
            "what they said; keep its step, its route and everything else.")


def _words(text: str) -> list[str]:
    return _WORD.findall(text.lower().replace("’", "'"))


def _shared_run(words: list[str], theirs: list[list[str]], length: int) -> str | None:
    """The longest run of at least `length` words that the reply shares with one of their messages."""
    best: list[str] = []
    for message in theirs:
        runs = {tuple(message[i:i + length]) for i in range(len(message) - length + 1)}
        i = 0
        while i <= len(words) - length:
            if tuple(words[i:i + length]) not in runs:
                i += 1
                continue
            end = i + length
            while end < len(words) and _contains(message, words[i:end + 1]):
                end += 1
            if end - i > len(best):
                best = words[i:end]
            i = end
    return " ".join(best) if best else None


def _contains(message: list[str], run: list[str]) -> bool:
    return any(message[j:j + len(run)] == run for j in range(len(message) - len(run) + 1))
