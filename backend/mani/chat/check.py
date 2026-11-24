# ABOUTME: The stock phrases and repeated openings code looks for in a reply before it is sent, the note that asks the
# ABOUTME: model to replace only that phrase, and the British spellings made American. Built from the 2026-11-23 reviews.

from __future__ import annotations

import re

# Each pattern is a kind of line said to everyone, which means nothing to this person: "That's a heavy thing to
# carry", "You're right", "That's a real shift". None is in a prompt file: they are the model's own habits, which the
# reviews of 2026-11-23 counted up to eleven in one conversation (docs/reviews/2026-11-23-reflective-live-chat-scored.md).
STOCK = [re.compile(pattern, re.IGNORECASE) for pattern in (
    r"\bthat'?s a (?:hard|heavy|rough|tough|lonely|frustrating|difficult|painful) "
    r"(?:one|thing|pair|place|spot|way|combination|stretch|road)\b[^.?!]*",
    r"\b(?:a lot|heavy|a heavy thing|a hard thing|too much) to (?:carry|hold|sit with|be holding)\b[^.?!]*",
    r"\b(?:a )?(?:heavy|hard|big) thing to (?:be )?(?:carry|carrying|hold|holding|sit with|call)\b[^.?!]*",
    r"\b(?:would|could) (?:get|wear|weigh|hang over|leave) anyone\b[^.?!]*",
    r"\bput that in your mouth\b",
    # Marking what they said, and the opener that acknowledges without changing anything.
    r"\bthat'?s a (?:real|good|big|great|fair) (?:shift|place|point|answer|reading|cost|thing to want)\b[^.?!]*",
    r"\byou got there yourself\b",
    r"\bthat costs something\b",
    r"\bgood place to land\b",
    r"\bthe doubt is fair\b",
    r"^\s*you'?re (?:absolutely )?right\b[^.?!]*",
    r"\bwhere does that leave\b[^.?!]*",
    r"\bboth sides (?:are )?on the table\b",
    r"\bits own kind of \w+",
    r"\btook the trouble\b",
)]


def stock_phrase(text: str) -> str | None:
    """The first stock phrase in the reply, as written there, or None."""
    for pattern in STOCK:
        if found := pattern.search(text):
            return found.group(0).strip()
    return None


_SENTENCE = re.compile(r"[^.!?\n]+")
_OPENING_WORDS = 4


def _opening(sentence: str) -> tuple[str, str] | None:
    words = re.findall(r"[\w']+", sentence)
    if len(words) < _OPENING_WORDS:
        return None
    return " ".join(w.lower() for w in words[:_OPENING_WORDS]), " ".join(words[:_OPENING_WORDS])


def repeated_opening(text: str, earlier: list[str]) -> str | None:
    """The first four words of a sentence that opens the way a sentence of an earlier reply did, as written in this
    reply, or None. Nothing in the prompt stops a reply saying again what an earlier reply said: "I'd like to
    understand…" opened four replies of the live chat of 2026-11-23, and "Monday is still Monday" two."""
    seen = {key for reply in earlier for sentence in _SENTENCE.findall(reply) if (key := (_opening(sentence) or ("",))[0])}
    for sentence in _SENTENCE.findall(text):
        if (found := _opening(sentence)) and found[0] in seen:
            return found[1]
    return None


def edit_note(draft: str, phrase: str) -> str:
    """What the model is told to get the same reply back with only the stock phrase replaced."""
    return (f'Your draft reply was: "{draft}" It uses "{phrase}", a line said to everyone or said before in this '
            "conversation, which means nothing to this person. Replace only that phrase with plain words about what "
            "they actually said, or drop it; keep every other word and every other field the same: the same action, "
            "stage, safety and notes.")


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
