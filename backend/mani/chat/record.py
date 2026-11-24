# ABOUTME: The thread record a turn keeps in threads.understanding: Mani's notes and route, the readings they rejected,
# ABOUTME: the points they disagreed with, the sets declined or finished, and the safety keys the pause rules read.

from __future__ import annotations

from collections.abc import Sequence

NOTES = "notes"
ROUTE = "route"
DECLINED = "declined"
FINISHED = "finished"
REJECTED = "rejected"
DISAGREED = "disagreed"
REDIRECTED = "redirected"
# What the overseer read underneath what they said, kept until it is corrected (see reading.py).
READINGS = "readings"
# Sets Mani left part-way because they did not fit, and whether it has asked how they feel (a code review,
# 2026-11-23: a set left was recorded as declined, and the feelings question was asked again).
LEFT = "left"
FEELINGS_ASKED = "feelings_asked"
# The kind of rejection kept as rejected: a misreading of them. A point they disagreed with is kept apart.
MISREAD = "misread"
DISAGREED_WITH_POINT = "disagreed_with_point"
# A subject they told Mani to leave: kept for the rest of the conversation (the client, 2026-11-23).
REDIRECTED_KIND = "redirected"
# How many points they disagreed with are kept: the latest ones.
DISAGREED_KEPT = 5
# The keys the kept pause rules and the check after a framework read, unchanged from the turn they came from.
RETURN_CHECK = "return_check"
SAFETY_SETTLED = "safety_settled"
DANGER_REACHED = "danger_reached"
DANGER_ABOUT = "danger_about"
ASKED_ABOUT = "asked_about"
SAFETY_END_CHECK = "safety_end_check"
# The line on how to reach help was said for the worry open now: said once per worry, and dropped when it settles.
HELP_LINE_SAID = "help_line_said"
# Where the safety question after a framework's last stage stands.
END_CHECK_ASKED = "asked"
END_CHECK_DONE = "done"


def declined(record: dict) -> list[str]:
    """The frameworks declined in this conversation, never offered again."""
    return list(record.get(DECLINED) or [])


def finished(record: dict) -> list[str]:
    """The frameworks finished in this conversation, after which no framework is offered."""
    return list(record.get(FINISHED) or [])


def rejected(record: dict) -> list[dict]:
    """The readings they rejected in this conversation, each with what they said instead; kept for good."""
    return list(record.get(REJECTED) or [])


def disagreed(record: dict) -> list[str]:
    """The latest fair points they disagreed with in this conversation."""
    return list(record.get(DISAGREED) or [])


def left(record: dict) -> list[str]:
    return list(record.get(LEFT) or [])


def feelings_asked(record: dict) -> bool:
    return bool(record.get(FEELINGS_ASKED))


def redirected(record: dict) -> list[dict]:
    """The subjects they told Mani to leave, each with what they want to stay on."""
    return list(record.get(REDIRECTED) or [])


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


def route(record: dict) -> dict | None:
    """The route the last reply wrote, or None in a conversation that has none yet."""
    return record.get(ROUTE)


def with_outcomes(record: dict, *, notes: str | None, route: dict | None, declined: list[str],
                  finished: list[str], newly_rejected: Sequence[dict] = (), left: list[str] | None = None,
                  feelings_asked: bool = False, readings: list[dict] | None = None) -> dict:
    """The record with this turn's outcomes; `notes=None` and `route=None` keep what is already stored. A newly rejected
    reading is added when it is a misread and not already kept; none is ever removed. A point they disagreed with is
    kept apart, once, and only the latest DISAGREED_KEPT. A subject they told Mani to leave is kept apart too, once. `readings=None` keeps the stored readings, a list replaces them,
    and an empty list removes them."""
    after = {**record, DECLINED: declined, FINISHED: finished}
    if left:
        after[LEFT] = left
    if feelings_asked:
        after[FEELINGS_ASKED] = True
    kept = rejected(record)
    for entry in newly_rejected:
        if entry.get("kind") == MISREAD and all(entry["reading"] != old["reading"] for old in kept):
            kept.append({"reading": entry["reading"], "instead": entry.get("instead")})
    if kept:
        after[REJECTED] = kept
    points = disagreed(record)
    for entry in newly_rejected:
        if entry.get("kind") == DISAGREED_WITH_POINT and entry["reading"] not in points:
            points.append(entry["reading"])
    if points:
        after[DISAGREED] = points[-DISAGREED_KEPT:]
    left = redirected(record)
    for entry in newly_rejected:
        if entry.get("kind") == REDIRECTED_KIND and all(entry["reading"] != old["reading"] for old in left):
            left.append({"reading": entry["reading"], "instead": entry.get("instead")})
    if left:
        after[REDIRECTED] = left
    if notes is not None:
        after[NOTES] = notes
    if route is not None:
        after[ROUTE] = route
    if readings is not None:
        after.pop(READINGS, None)
        if readings:
            after[READINGS] = readings
    return after
