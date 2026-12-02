# ABOUTME: Puts a reply's one question after its text, holds an open-chat reply to that question, and says which it
# ABOUTME: asked so the next reply can be told. No model, no judgment of the words.

from __future__ import annotations

import re

from mani.chat.styles.supportive.repairs import without_dashes

# A sentence ends at . ? or ! (with any closing quote) when a capital letter or the end of the text follows, so a
# question quoted inside a sentence ('He said "why me?" and left') does not end it. A question mark with no closing
# quote also ends one before a lowercase word ("Was it hard? maybe") or straight into a capital ("Really?Yes"); a link's
# "?topic=" runs into lowercase with no space, so it does not.
SENTENCE_END = re.compile(r"[.?!]+[\"'”’)]*(?=\s+[\"“‘(]?[A-Z]|\s*$)|\?+(?=\s+[a-z]|[A-Z])")
_CLOSING = "\"'”’)"


def sentences(text: str) -> list[str]:
    """The text's sentences in order, each with its line breaks and runs of spaces folded to one space."""
    found, start = [], 0
    for end in SENTENCE_END.finditer(text):
        found.append(text[start:end.end()])
        start = end.end()
    found.append(text[start:])
    return [folded for piece in found if (folded := " ".join(piece.split()))]


def _asks(sentence: str) -> bool:
    return sentence.rstrip(_CLOSING).endswith("?")


# What an open-chat question can be for (TurnReply.question.intent), in the order the client's threshold chats work a
# problem: what exactly needs to change, what they have tried, what stops them, what it could cost them, how it affects
# them, what they conclude about themselves, and what they want (muhammad, 2026-12-01, replacing situation, feeling,
# belief, wants and step).
INTENTS = ("problem", "tried", "obstacle", "stakes", "impact", "belief", "goal")

# The reply's moves (TurnReply.question.move) that ask nothing.
ASKS_NOTHING = ("give", "stay")
# What their latest message is, as the reply reads it (TurnReply.question.latest), when it gets no question at all.
FRUSTRATED = "frustrated"
WANTS_TO_STOP = "wants_to_stop"


def _pieces(text: str) -> list[str]:
    """The text cut at each sentence end, with everything between kept, so joining the pieces gives the text back."""
    pieces, start = [], 0
    for end in SENTENCE_END.finditer(text):
        pieces.append(text[start:end.end()])
        start = end.end()
    pieces.append(text[start:])
    return pieces


def _quoted(text: str) -> list[tuple[int, int]]:
    """Where the text quotes words in double quotes: wording written for them to say or send, whose questions are
    theirs, never Mani's own ("You could say: \"Can we move the deadline?\"")."""
    spans, start = [], None
    for i, ch in enumerate(text):
        if ch == "“" or (ch == '"' and start is None):
            start = i if start is None else start
        elif ch in "”\"" and start is not None:
            spans.append((start, i + 1))
            start = None
    return spans


def _own_asking(pieces: list[str]) -> list[int]:
    """The places of the sentences that ask a question of Mani's own: a question inside quoted wording is not one."""
    spans, at, own = _quoted("".join(pieces)), 0, []
    for i, piece in enumerate(pieces):
        end = at + len(piece.rstrip()) - 1
        if piece.strip() and _asks(piece.strip()) and not any(a <= end < b for a, b in spans):
            own.append(i)
        at += len(piece)
    return own


def _tidied(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", "\n".join(line.rstrip() for line in text.split("\n"))).strip()


def with_question(text: str, ask: str) -> str:
    """The reply as sent: its text, then the question it chose on a line of its own, unless the text already asks it."""
    text, ask = text.strip(), ask.strip()
    return text if ask and ask in text else "\n\n".join(part for part in (text, ask) if part)


def held_to_one(text: str, ask: str, latest: str, *, open_chat: bool = True) -> tuple[str, str, str | None]:
    """A reply as sent, the one question it asks ("" for none), and why a question was taken out (None when none was).
    After a wish to stop it asks nothing, wherever it is (R95), and in the open chat nothing after a message frustrated
    with Mani either. Otherwise, outside the open chat, the question it chose (`ask`) follows its text as written. In the
    open chat that question goes after the text and a question the text asks of its own is taken out; with no `ask`,
    the text keeps only its last question. Quoted wording keeps its questions, and the rest stays exactly as written.
    A turn held for safety never comes here: its safety question is never taken out."""
    ask = ask.strip()
    latest = latest.strip().lower()
    pieces = _pieces(text)
    asking = _own_asking(pieces)
    if latest == WANTS_TO_STOP or (open_chat and latest == FRUSTRATED):
        cut = asking
        why = (("question after a wish to stop" if latest == WANTS_TO_STOP else "question after frustration")
               if asking or ask else None)
        ask = ""
    elif not open_chat:
        return with_question(text, ask), ask, None
    elif ask:
        cut, why = asking, "question in the text" if asking else None
    else:
        cut, why = asking[:-1], "more than one question" if len(asking) > 1 else None
    if cut:
        text = _tidied("".join(piece for i, piece in enumerate(pieces) if i not in cut))
    if ask:
        return with_question(text, ask), ask, why
    own = _own_asking(_pieces(text))
    return text, (" ".join(_pieces(text)[own[-1]].split()) if own else ""), why


def as_sent(reply, *, guarded: bool, open_chat: bool) -> tuple[str, str, str | None]:
    """The reply's own words as the person reads them, before code adds its pieces (the call-now line, the five
    steps): the question it asks, and why one was taken out. A turn guarded for safety keeps its question as written.
    The evaluation scores this same text."""
    if guarded:
        text, asked, cut = with_question(reply.text, reply.question.ask), reply.question.ask.strip(), None
    else:
        text, asked, cut = held_to_one(reply.text, reply.question.ask, reply.question.latest, open_chat=open_chat)
    return without_dashes(text).strip(), without_dashes(asked).strip(), cut


def plan_mismatch(question, asked: str) -> list[str]:
    """Where the reply's plan and what it sent disagree, for the trace only: a question on a move that asks nothing, a
    question with no job, or a job with no question."""
    move, intent = question.move.strip().lower(), question.intent.strip().lower()
    found = []
    if asked and move in ASKS_NOTHING:
        found.append(f"asked on a {move} move")
    if asked and intent in ("", "none"):
        found.append("asked with no job")
    if not asked and intent in INTENTS:
        found.append(f"{intent} job with no question")
    return found
