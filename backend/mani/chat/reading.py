# ABOUTME: Keeps the overseer's readings of the person: verifies each quote against their words, settles a guess once a
# ABOUTME: reflection of it is taken up, hands corrections to the rejected list, and recognizes a short "what?".

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass

from mani.chat import record as thread_record
from mani.chat.reply import Reading, Underneath

# How many readings are kept: past it, the oldest guess goes first.
MAX_KEPT = 6
GUESSED = "guessed"
FITS = "fits"
# A message this short and no more can be nothing but a request to explain.
CONFUSED_MAX_WORDS = 8
_CONFUSED = {"what", "huh", "what do you mean", "what does that mean", "i don't understand", "i don't get it",
             "meaning", "sorry", "come again", "what is that", "i'm confused"}
_QUOTES = str.maketrans({"‘": "'", "’": "'", "ʼ": "'"})
_NOT_WORDS = re.compile(r"[^\w' ]|_")


def normalize(text: str) -> str:
    """The text in lower case with curly quotes straightened, every character that is not a letter, digit, apostrophe
    or space turned into a space, and the spaces collapsed."""
    return " ".join(_NOT_WORDS.sub(" ", text.casefold().translate(_QUOTES)).split())


def quoted(quote: str, texts: Sequence[str]) -> bool:
    """Whether the quote, once normalized and not empty, appears in one of the texts."""
    wanted = normalize(quote)
    return bool(wanted) and any(wanted in normalize(text) for text in texts)


def kept(record: dict) -> list[dict]:
    """The readings kept in this conversation, oldest first."""
    return [dict(entry) for entry in record.get(thread_record.READINGS) or []]


def settled_belief(readings: list[dict]) -> str | None:
    """The text of the most recent belief they took as theirs, or None."""
    return next((entry["text"] for entry in reversed(readings) if entry["kind"] == "belief" and entry["status"] == FITS),
                None)


@dataclass(frozen=True)
class Applied:
    """The readings after a turn, the corrections to hand to the rejected list, and what became of each entry."""

    readings: list[dict]
    corrected: list[dict]
    trace: list[dict]


def _number(entry: dict) -> int:
    return int(entry["id"][1:])


def _drop_for_cap(readings: list[dict], trace: list[dict]) -> None:
    while len(readings) > MAX_KEPT:
        oldest = next((entry for entry in readings if entry["status"] == GUESSED), readings[0])
        readings.remove(oldest)
        trace.append({"text": oldest["text"], "outcome": "dropped_cap"})


def apply(record: dict, reading: Reading, *, their_messages: Sequence[str], last_reply: str | None) -> Applied:
    """The record's readings with this turn's entries applied. A new guess rests on a quote of theirs, and is dropped
    when the quote is not in their messages or the guess was rejected before; a correction is never dropped. A guess settles only when the words that
    said it back are in Mani's last reply, or, for a belief, when a quote of theirs states it in their own words."""
    readings = kept(record)
    refused = {normalize(entry["reading"]) for entry in thread_record.rejected(record)}
    latest = max((_number(entry) for entry in readings), default=0)
    corrected: list[dict] = []
    trace: list[dict] = []

    def said_back(entry: Underneath) -> bool:
        return bool(last_reply) and entry.said_back is not None and quoted(entry.said_back, [last_reply])

    def correct(entry: Underneath, text: str) -> None:
        corrected.append({"reading": text, "kind": thread_record.MISREAD, "instead": entry.instead})
        refused.add(normalize(text))
        trace.append({"text": text, "outcome": "corrected"})

    for entry in reading.underneath:
        if entry.id is not None:
            stored = next((candidate for candidate in readings if candidate["id"] == entry.id), None)
            if stored is None:
                trace.append({"text": entry.text, "outcome": "dropped_unknown_id"})
            elif entry.answer == "corrected":
                readings.remove(stored)
                correct(entry, stored["text"])
            elif (entry.answer == "fits" and said_back(entry)) or (
                    stored["kind"] == "belief" and entry.in_their_words and quoted(entry.quote, their_messages)):
                stored["status"] = FITS
                trace.append({"text": stored["text"], "outcome": "fits"})
            elif entry.answer == "unanswered" and said_back(entry):
                stored["said_back_once"] = True
                trace.append({"text": stored["text"], "outcome": "unanswered"})
            else:
                trace.append({"text": stored["text"], "outcome": "kept"})
        elif entry.answer == "corrected":
            correct(entry, entry.text)
        elif not quoted(entry.quote, their_messages):
            trace.append({"text": entry.text, "outcome": "dropped_quote"})
        elif normalize(entry.text) in refused:
            trace.append({"text": entry.text, "outcome": "dropped_rejected"})
        else:
            settled = (entry.answer == "fits" and said_back(entry)) or (entry.kind == "belief" and entry.in_their_words)
            latest += 1
            readings.append({"id": f"r{latest}", "kind": entry.kind, "text": entry.text, "quote": entry.quote,
                             "status": FITS if settled else GUESSED,
                             "said_back_once": entry.answer == "unanswered" and said_back(entry)})
            trace.append({"text": entry.text, "outcome": FITS if settled else "kept"})
    _drop_for_cap(readings, trace)
    return Applied(readings=readings, corrected=corrected, trace=trace)


def confused(message: str) -> bool:
    """Whether the message is a short one that only asks what Mani meant."""
    if len(message.split()) > CONFUSED_MAX_WORDS:
        return False
    return normalize(message).replace("dont", "don't") in _CONFUSED
