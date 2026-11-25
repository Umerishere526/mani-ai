# ABOUTME: The stock lines and repeated openings code looks for in a draft, the note that asks for plain words in their
# ABOUTME: place, and the British spellings made American before a reply is sent.

from __future__ import annotations

import re
from collections.abc import Sequence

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
    # Wording that apologises for itself, claims feeling, or promises that it will be all right.
    r"\bthat was a clumsy way\b[^.?!]*",
    r"\bI (?:truly |really |completely )?(?:empathi[sz]e|understand (?:exactly )?how you feel)\b[^.?!]*",
    r"\b(?:don'?t (?:you )?worry|there'?s a way out|you'?ll be (?:fine|okay|ok)|everything will be (?:fine|okay|ok))\b[^.?!]*",
    # Phrases the prompt asks the writer to avoid. A plain "That makes sense" is ordinary speech and is not one.
    r"\bI hear you\b[^.?!]*",
    r"\bthat makes (?:complete|total|perfect) sense\b[^.?!]*",
    r"\bI can (?:only )?imagine how\b[^.?!]*",
    r"\bit sounds like you'?re navigating\b[^.?!]*",
)]


def stock_phrase(text: str) -> str | None:
    """The first stock phrase in the reply, as written there, or None."""
    for pattern in STOCK:
        if found := pattern.search(text):
            return found.group(0).strip()
    return None


# Wording that analyses the person instead of saying what they said.
ANALYSIS = [re.compile(pattern, re.IGNORECASE) for pattern in (
    r"sitting (badly|with you|right)",
    r"(?:a|this|that) gap between (?:you|the two of you)",
    r"conflict(ing)? (between|feelings)",
    r"(doesn't|don't) (align with|match (how|who|what) you)",
    r"a disconnect between",
    r"carrying feelings of",
    r"underlying concern",
    r"struggling with the situation",
)]


def analysis_phrase(text: str) -> str | None:
    """The first analysis phrase in the reply, as written there, or None."""
    for pattern in ANALYSIS:
        if found := pattern.search(text):
            return found.group(0)
    return None


_SENTENCE = re.compile(r"[^.!?\n]+[.!?]*")
_OPENING_WORDS = 4
# A stage's line, said each time a set reaches that stage: "D is for Dispute." in ABCDE, "Step 3 is Explore What Makes
# the Thought Feel True." in Thought Reframe. It stands at the start of the text, after a newline, or after a sentence
# end with its closing quote; `key` is the letter or step number that names the stage.
STAGE_LINE = re.compile(
    r"""(?:^|(?<=\n)|(?<=[.!?]\s)|(?<=[.!?]["'\u201d\u2019]\s))(?P<key>[A-Z] is for|Step \d+ is) [A-Z][^.!?\n]*[.!?]*""")


def one_stage_line(text: str, entered: str | None) -> str:
    """The text with every stage's line removed but the first one of the stage the set reaches this turn, `entered`
    (None when the set stays on its stage, which keeps none); a line is known by its letter or step number, not its
    wording. A line is deleted where it stands, with one adjacent space, and the rest of the text is left as written.
    When `entered` is given and the text never says it, it opens the reply as its own paragraph. The writer said A's,
    B's and C's lines in one reply while the set stood at A (muhammad's brother chat, 2026-11-25)."""
    key = STAGE_LINE.match(entered)["key"] if entered else None
    kept = False

    def without_lines(paragraph: str) -> str:
        nonlocal kept
        out, at = [], 0
        for found in STAGE_LINE.finditer(paragraph):
            if not kept and found["key"] == key:
                kept = True
                continue
            out.append(paragraph[at:found.start()])
            at = found.end()
            if paragraph[at:at + 1] == " ":
                at += 1
        out.append(paragraph[at:])
        return "".join(out).rstrip() if at == len(paragraph) and out[:-1] else "".join(out)

    paragraphs = []
    for paragraph in text.split("\n\n"):
        stripped = without_lines(paragraph)
        if stripped != paragraph and not stripped.strip():
            continue
        paragraphs.append(stripped)
    if entered and key and not re.search(rf"\b{re.escape(key)}\b", text):
        paragraphs.insert(0, entered)
    return "\n\n".join(paragraphs).strip()


def _statements(text: str) -> list[str]:
    """The sentences of the text that state something. A question is left out, since one may rightly be asked again
    (D's "What might make you question that?" for each thing they give in support), and so is a stage's line."""
    return [sentence for sentence in _SENTENCE.findall(text)
            if "?" not in sentence and not STAGE_LINE.match(sentence.lstrip())]


def questions(text: str) -> list[str]:
    """The sentences of the text that ask something, in order."""
    return [sentence.strip() for sentence in _SENTENCE.findall(text) if "?" in sentence]


def _normalized(question: str) -> str:
    return " ".join(re.sub(r"[^\w\s']", "", question.lower()).split())


def repeated_question(text: str, earlier: Sequence[str]) -> str | None:
    """A question of the reply, lowercased and without punctuation, that an earlier reply asked in the same words, or
    None."""
    asked = {_normalized(question) for reply in earlier for question in questions(reply)}
    for question in questions(text):
        if (key := _normalized(question)) in asked:
            return key
    return None


def _opening(sentence: str) -> tuple[str, str] | None:
    words = re.findall(r"[\w']+", sentence)
    if len(words) < _OPENING_WORDS:
        return None
    return " ".join(w.lower() for w in words[:_OPENING_WORDS]), " ".join(words[:_OPENING_WORDS])


def repeated_opening(text: str, earlier: list[str]) -> str | None:
    """The first four words of a statement that opens the way a statement of an earlier reply did, as written in this
    reply, or None. Nothing in the prompt stops a reply saying again what an earlier reply said: "I'd like to
    understand…" opened four replies of the live chat of 2026-11-23, and "Monday is still Monday" two."""
    seen = {key for reply in earlier for sentence in _statements(reply) if (key := (_opening(sentence) or ("",))[0])}
    for sentence in _statements(text):
        if (found := _opening(sentence)) and found[0] in seen:
            return found[1]
    return None


def habit(text: str, earlier: list[str]) -> str | None:
    """The first stock line in the reply, else the first repeated opening, or None."""
    return stock_phrase(text) or repeated_opening(text, earlier)


def stock_note(line: str) -> str:
    """What the writer is told when its draft holds a line said to everyone or said before."""
    return (f'Your draft says "{line}", a line said to everyone or said before in this conversation. Put plain words '
            "about what they said in its place, or drop it; keep everything else.")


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
