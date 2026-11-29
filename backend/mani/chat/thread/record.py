# ABOUTME: The thread record a turn keeps in threads.understanding: Mani's notes, where it judged the conversation stands,
# ABOUTME: its questions and points, the frameworks declined or finished, and the safety keys the pause rules read. Pure helpers; the turn writes the result.

from __future__ import annotations

NOTES = "notes"
# Each open-chat reply, oldest first: the question it asked ("" for none) and what that question was for.
QUESTIONS = "questions"
QUESTIONS_KEPT = 12
# The points Mani has made to them, oldest first, each in a few words, so the next reply never makes one again.
POINTS = "points"
POINTS_KEPT = 12
# Which of the steps in mani.md's "What the conversation is for" the conversation had reached after Mani's last reply,
# as that reply judged it (TurnReply.where), in their order, each with how the facts name it. Code keeps it and hands it
# back; it decides nothing on it.
WHERE = "where"
STEPS = {
    "arrived": "they arrived and you heard them",
    "what_happened": "what happened, or what is going on",
    "what_it_does": "what it does to them",
    "what_it_means": "what it means to them and what they tell themselves about it",
    "core": "you said the core back",
    "offer": "you offered the set of questions",
    "set": "the set, one stage at a time",
    "after": "after the set",
}
DECLINED = "declined"
FINISHED = "finished"
# The safety keys: where the question owed after a pause stands, whether a worry settled and whether danger was reached
# (each lasts the conversation), and whose danger the open worry is about (only while it is open).
RETURN_CHECK = "return_check"
SAFETY_SETTLED = "safety_settled"
DANGER_REACHED = "danger_reached"
ABOUT = "worry_about"
# How many messages in a row were read as no concern while an unsure worry stayed open (worry.CALM_TO_CLEAR).
CALM = "worry_calm"
SAFETY_END_CHECK = "safety_end_check"
# Where the safety question after a framework's last stage stands.
END_CHECK_ASKED = "asked"
END_CHECK_DONE = "done"


def declined(record: dict) -> list[str]:
    """The frameworks declined in this conversation, never offered again."""
    return list(record.get(DECLINED) or [])


def finished(record: dict) -> list[str]:
    """The frameworks finished in this conversation, after which no framework is offered."""
    return list(record.get(FINISHED) or [])


def questions(record: dict) -> list[dict]:
    """The open-chat replies kept, oldest first, each as {"q": the question or "", "intent": what it was for}."""
    return list(record.get(QUESTIONS) or [])


def with_question(record: dict, question: str, intent: str) -> dict:
    """The record with this reply's question added, keeping the latest QUESTIONS_KEPT."""
    return {**record, QUESTIONS: [*questions(record), {"q": question, "intent": intent}][-QUESTIONS_KEPT:]}


def points(record: dict) -> list[str]:
    """The points Mani has already made in this conversation, oldest first."""
    return list(record.get(POINTS) or [])


def with_point(record: dict, point: str) -> dict:
    """The record with this reply's point added, keeping the latest POINTS_KEPT; an empty point adds nothing."""
    point = " ".join(point.split())
    return {**record, POINTS: [*points(record), point][-POINTS_KEPT:]} if point else record


def return_check(record: dict, pause_id: str, state: str) -> dict:
    """The record with the question about pause `pause_id` at `state`: asked, or answered."""
    return {**record, RETURN_CHECK: {"pause": pause_id, "state": state}}


def return_check_pause(record: dict, *, state: str | None = None) -> str | None:
    """The pause the record's return check is about, or None; with `state`, only while it stands at that state."""
    check = record.get(RETURN_CHECK) or {}
    return check.get("pause") if state is None or check.get("state") == state else None


def end_check(record: dict) -> str | None:
    """Where the safety question after a framework's last stage stands: asked, done, or None."""
    return record.get(SAFETY_END_CHECK)


def where(record: dict) -> str | None:
    """The step the conversation had reached after Mani's last reply, as it judged it, or None before it judged one."""
    return record.get(WHERE)


def with_where(record: dict, step: str) -> dict:
    """The record with the step this reply judged the conversation at; a value that is not one of the steps keeps the
    one already stored."""
    step = step.strip().lower()
    return {**record, WHERE: step} if step in STEPS else record


def with_outcomes(record: dict, *, notes: str | None, declined: list[str], finished: list[str]) -> dict:
    """The record with this turn's outcomes; `notes=None` keeps the notes already stored."""
    after = {**record, DECLINED: declined, FINISHED: finished}
    if notes is not None:
        after[NOTES] = notes
    return after
