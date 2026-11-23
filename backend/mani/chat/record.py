# ABOUTME: The thread record a turn keeps in threads.understanding: what they said, confirmed and rejected, Mani's
# ABOUTME: guesses, challenges, answered stages and steps, sets declined or finished, and the safety keys. Pure helpers.

from __future__ import annotations

from collections.abc import Callable, Sequence

from mani.chat import evidence
from mani.chat.plan import Plan

NOTES = "notes"
ROUTE = "route"
DECLINED = "declined"
FINISHED = "finished"
REJECTED = "rejected"
SAID = "said"
CONFIRMED = "confirmed"
GUESSES = "guesses"
CHALLENGES = "challenges"
STAGES = "stages"
STEPS = "steps"
GOAL = "goal"
OPEN_THREADS = "open_threads"
RELATED = "related"
# A challenge that went nowhere this many times is dropped and never raised again.
DROPPED_AFTER = 2
# The kind of rejection code keeps: a misreading of them. A point they disagreed with is never kept, so it stays open.
MISREAD = "misread"
# The keys the kept pause rules and the check after a framework read, unchanged from the turn they came from.
RETURN_CHECK = "return_check"
SAFETY_SETTLED = "safety_settled"
DANGER_REACHED = "danger_reached"
DANGER_ABOUT = "danger_about"
ASKED_ABOUT = "asked_about"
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


def rejected(record: dict) -> list[dict]:
    """The readings they rejected in this conversation, each with what they said instead; kept for good."""
    return list(record.get(REJECTED) or [])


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
                  finished: list[str], newly_rejected: Sequence[dict] = ()) -> dict:
    """The record with this turn's outcomes; `notes=None` and `route=None` keep what is already stored. A newly rejected
    reading is added when it is a misread and not already kept; none is ever removed."""
    after = {**record, DECLINED: declined, FINISHED: finished}
    kept = rejected(record)
    for entry in newly_rejected:
        if entry.get("kind") == MISREAD and all(entry["reading"] != old["reading"] for old in kept):
            kept.append({"reading": entry["reading"], "instead": entry.get("instead")})
    if kept:
        after[REJECTED] = kept
    if notes is not None:
        after[NOTES] = notes
    if route is not None:
        after[ROUTE] = route
    return after


def said(record: dict) -> list[dict]:
    """What they said that matters, each checked against the message it names; ids are positions in this list."""
    return list(record.get(SAID) or [])


def confirmed(record: dict) -> list[dict]:
    return list(record.get(CONFIRMED) or [])


def guesses(record: dict) -> dict:
    """Mani's readings last turn: guesses, never evidence."""
    return dict(record.get(GUESSES) or {})


def challenges(record: dict) -> list[dict]:
    return [dict(c) for c in record.get(CHALLENGES) or []]


def stages(record: dict) -> dict[str, list[int]]:
    """Each answered stage of the set, with the said entries that answer it."""
    return dict(record.get(STAGES) or {})


def steps(record: dict) -> list[dict]:
    return [dict(s) for s in record.get(STEPS) or []]


def goal(record: dict) -> dict | None:
    return record.get(GOAL)


def open_threads(record: dict) -> list[str]:
    return list(record.get(OPEN_THREADS) or [])


def related(record: dict) -> bool:
    return bool(record.get(RELATED))


def same_evidence(record: dict, said_id: int) -> int:
    """The entry at the root of a chain of restatements: new wording of the same thing is the same evidence."""
    entries = said(record)
    seen = set()
    while (0 <= said_id < len(entries) and (root := entries[said_id].get("restates")) is not None
           and said_id not in seen):
        seen.add(said_id)
        said_id = root
    return said_id


def open_challenge(record: dict) -> int | None:
    """The latest challenge still standing, by its position."""
    for index in range(len(challenges(record)) - 1, -1, -1):
        if challenges(record)[index]["status"] != "dropped":
            return index
    return None


def citations(record: dict, plan: Plan, theirs: list[str]) -> tuple[list[dict], Callable[[list[int]], list[int]]]:
    """The plan's new said entries that are kept, and how its citations map onto kept ids: an id of an entry kept
    earlier stands, an id of a new entry follows it to its kept id, and an id of anything not kept is dropped."""
    before = said(record)
    new, ids = evidence.kept(plan.said, theirs, first_id=len(before))

    def remap(cited: list[int]) -> list[int]:
        return [c if c < len(before) else ids[c] for c in cited if 0 <= c < len(before) or c in ids]

    return new, remap


def with_turn(record: dict, plan: Plan, theirs: list[str], *, declined: list[str], finished: list[str], step: str,
              adds: str | None, question: str | None, challenge: dict | None) -> dict:
    """The record after this turn: what settle let through, the plan's evidence checked against their messages. A
    stored `route` or `notes` from before stage 2 is not carried."""
    after = {k: v for k, v in record.items() if k not in (ROUTE, NOTES)}
    after[DECLINED], after[FINISHED] = declined, finished
    new, remap = citations(record, plan, theirs)
    after[SAID] = said(record) + new
    after[CONFIRMED] = confirmed(record) + [{"reading": c.reading, "said": cited[0]} for c in plan.confirmed
                                            if (cited := remap([c.said]))]
    kept_rejected = rejected(record)
    the_steps, the_challenges = steps(record), challenges(record)
    if plan.landed is not None and the_steps:
        the_steps[-1]["landed"] = plan.landed
        if plan.landed == "nowhere" and the_steps[-1].get("challenge") is not None:
            raised = the_challenges[the_steps[-1]["challenge"]]
            raised["nowhere"] += 1
            if raised["nowhere"] >= DROPPED_AFTER:
                raised["status"] = "dropped"
    for pushback in plan.pushback:
        if not remap(pushback.said):
            continue
        if pushback.kind == MISREAD and all(pushback.about != old["reading"] for old in kept_rejected):
            kept_rejected.append({"reading": pushback.about, "instead": pushback.instead})
        elif (pushback.kind == "disagreed_with_point"
              and (index := open_challenge({CHALLENGES: the_challenges})) is not None):
            the_challenges[index]["status"] = "held"
        elif pushback.kind == "already_said" and the_steps:
            the_steps[-1]["answered"] = True
    if kept_rejected:
        after[REJECTED] = kept_rejected
    after[GUESSES] = plan.guesses.model_dump(mode="json")
    after[OPEN_THREADS] = list(plan.open_threads)
    if plan.goal is not None and (cited := remap(plan.goal.said)):
        after[GOAL] = {"summary": plan.goal.summary, "said": cited}
    answered = stages(record)
    for answer in plan.set.stages_answered:
        cited = remap(answer.said)
        if answer.said and len(cited) == len(answer.said):
            answered[answer.stage] = cited
    after[STAGES] = answered
    challenge_index = _with_challenge(the_challenges, challenge, remap, {SAID: after[SAID]})
    after[CHALLENGES] = the_challenges
    after[STEPS] = the_steps + [{"step": step, "question": question, "adds": adds, "landed": None,
                                 "challenge": challenge_index}]
    if step == "relate" or related(record):
        after[RELATED] = True
    return after


def _with_challenge(the_challenges: list[dict], challenge: dict | None, remap: Callable[[list[int]], list[int]],
                    with_said: dict) -> int | None:
    """Records what settle let through for a challenge; the position of the challenge this reply makes, if any."""
    if challenge is None or challenge["move"] == "none":
        return None
    grounded = remap(challenge["grounded_in"])
    roots = sorted({same_evidence(with_said, c) for c in grounded})
    if challenge["move"] == "raise":
        the_challenges.append({"point": challenge["point"], "grounded_in": grounded, "used": roots, "nowhere": 0,
                               "status": "raised"})
        return len(the_challenges) - 1
    index = open_challenge({CHALLENGES: the_challenges})
    if index is None:
        return None
    if challenge["move"] == "drop":
        the_challenges[index]["status"] = "dropped"
        return None
    the_challenges[index]["status"] = "reworded" if challenge["move"] == "reword" else "raised"
    the_challenges[index]["used"] = sorted(set(the_challenges[index]["used"]) | set(roots))
    the_challenges[index]["grounded_in"] = grounded
    return index
