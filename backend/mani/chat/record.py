# ABOUTME: The thread record a turn keeps in threads.understanding: Mani's notes, the people and events they spoke of,
# ABOUTME: what each reply asked and gave, the frameworks declined or finished, the phase keys and the safety keys.

from __future__ import annotations

NOTES = "notes"
# Who they spoke of and what happened, as the model rewrites them each turn, cut to these bounds so the facts stay
# short.
PEOPLE = "people"
PEOPLE_KEPT = 8
EVENTS = "events"
EVENTS_KEPT = 10
# The longest a name or relation, and a line of what they said, may be (in characters).
NAME_CHARS = 60
LINE_CHARS = 200
WHEN = ("past", "now", "upcoming", "unsaid")
# Each reply, oldest first: the question it asked ("" for none) and what that question was for, whether it was in the
# open chat, its move and the gist of what it gave, its opening words, and once their next message answers its
# question, the gist of that answer.
REPLIES = "replies"
REPLIES_KEPT = 12
# What a reply mainly does (TurnReply.said.move); anything else is kept as "other".
MOVES = ("acknowledge", "reflect", "reassure", "highlight", "summarize", "explain", "help")
GIST_CHARS = 80
# The most of the word an acknowledgement used for how their experience feels.
FEELING_CHARS = 30
OPENING_WORDS = 4
DECLINED = "declined"
FINISHED = "finished"
# A request they made (an example, the words to say, help deciding, a tool, what to do) that the latest reply did not
# fully give, as that reply wrote it; shown to the next turn until a reply gives it (muhammad's email of 2026-11-25:
# "MANI remembers and keeps user requests in mind on every turn").
PENDING_REQUEST = "pending_request"
# The belief or troubling thought Mani's last reply recorded from their words, and whether that reply said the
# framework would not help them now: what makes the offer due, or holds it back, on the next reply.
BELIEF_SHOWN = "belief_shown"
UNFIT_LAST = "unfit_last"
# How many replies in a row held back an offer that was due, to stay with what the person had just said.
OFFER_HELD = "offer_held"
# The areas Mani's last reply reported it does not know yet (decide.AREAS), and how many replies considered one while
# the offer was due. The next reply is told what is unknown, to consider before the framework; these are principles
# that guide its judgment, and code refuses no offer over them (Manasa, 2026-12-15). After OFFER_CONSIDERED_MOST such
# replies it is told to introduce the framework: left to itself Mani asked questions on five replies it could have
# offered on (the rerun of 2026-12-13).
AREAS_UNKNOWN = "areas_unknown"
OFFER_CONSIDERED = "offer_considered"
OFFER_CONSIDERED_MOST = 4
# The most of the belief kept: connected beliefs are said together, so it may run to two sentences.
BELIEF_CHARS = 300
REQUEST_CHARS = 200
# The library section the conversation is closest to, as the latest reply that named a valid one said.
LIBRARY = "library"
# Where the question owed after a pause stands (worry.record_after).
RETURN_CHECK = "return_check"
# Her plan question is done in this conversation: it went out, or a plan or an act was told, so it is never asked.
PLAN_ASKED = "worry_plan_asked"
# Thoughts of ending their life, a plan or an act was disclosed in this conversation: it stays in the safety track to
# its end, never cleared (muhammad, 2026-12-01). A new conversation starts without it.
SAFETY_TRACK = "safety_track"
# Thoughts of ending their life were told and her plan question has not gone out yet (the chat was restricted for
# another danger, the question about a pause came first, or the reply came back empty): the next turn that can ask it
# does.
PLAN_OWED = "worry_plan_owed"
# Her question whether they can keep themselves safe was asked in this conversation, or settled by what they told.
SAFE_NOW_ASKED = "worry_safe_now_asked"
# The safety question Mani's last reply asked and their next message answers: "plan" for her plan question,
# "plan_unclear" for her follow-up after an unclear answer to it, "safe_now" for her question about keeping safe.
SAFETY_PENDING = "safety_pending"
# A safety worry was raised in this conversation and nothing they said has settled it: no framework is offered until
# they say they are safe or explain their words meant something else.
SAFETY_UNRESOLVED = "safety_unresolved"
# The most serious concern this conversation has shown help for (a danger.Row value): help is surfaced again only for
# one more serious.
SAFETY_SHOWN = "safety_shown"


# The conversation's phase as code moved it (chat/phase.py).
PHASE = "phase"
# An offer's buttons went out in this conversation; her ABCDE document bars the framework here (abuse or danger whose
# reality would be the thing examined). Either lets understand move on to practical steps.
OFFER_MADE = "offer_made"
OFFER_BARRED = "offer_barred"
# What the offer said ABCDE would help them with, for the goal line of her explanation.
OFFER_PURPOSE = "offer_purpose"
# An offer they moved past without starting it: no offer comes again unless they ask for the framework.
SET_ASIDE = "set_aside"
# The open offer was answered once with neither one of her labels nor a clear no, and its buttons showed again: the
# next such answer sets it aside. Cleared by any turn that does not keep an offer open.
OFFER_KEPT = "offer_kept"
# A step back to understand happened once in this conversation; the conclusion was given once.
STEPPED_BACK = "stepped_back"
# After the step back, the reply to their answer about what is still unresolved stayed with it: the next may move on.
UNRESOLVED_HEARD = "unresolved_heard"
# The last reply asked to move on to practical steps while the conversation was still in understand, and code
# refused it: the next reply is told, with what comes first.
STEPS_REFUSED = "steps_refused"
# At the framework's own feelings check they said they feel better: her question on what helped follows, and how
# they feel is never asked a second time.
FELT_BETTER = "felt_better"
CONCLUDED = "concluded"
# The closing buttons went out under a wish to stop before the conclusion: they never show again, and the conclusion
# still comes if they carry on.
CLOSE_SHOWN = "close_shown"
# A plan was agreed on a reply whose close went out in place of the feelings buttons: how they feel about it is asked
# with their next reply. False once it was asked.
PLAN_AGREED = "plan_agreed"
# Their answer to how they feel about the plan neither settled them nor said it did not help (Feel the same, I'm not
# sure yet), and the conversation went back to practical. False once how they feel is asked again.
UNSETTLED = "unsettled"
# The frameworks whose set ended because it was not helping: unlike one worked through to its feelings check, it comes
# back when they ask for it.
UNHELPED = "unhelped"
# The frameworks an outright ask for practical help ended before the last stage, each with the stage it stopped at:
# when the belief comes back, Mani takes it up in conversation from there (muhammad, 2026-12-09).
STOPPED_AT = "stopped_at"


def phase(record: dict) -> str | None:
    """The phase code last moved the conversation to, or None before it moved."""
    return record.get(PHASE)


def offer_made(record: dict) -> bool:
    """Whether an offer's buttons went out in this conversation."""
    return bool(record.get(OFFER_MADE))


def offer_barred(record: dict) -> bool:
    """Whether her ABCDE document bars the framework in this conversation."""
    return bool(record.get(OFFER_BARRED))


def in_safety_track(record: dict | None) -> bool:
    """Whether this conversation is in the safety track: held for safety on every turn to its end."""
    return bool((record or {}).get(SAFETY_TRACK))


def safety_unresolved(record: dict) -> bool:
    """Whether a safety worry raised in this conversation is still unsettled."""
    return bool(record.get(SAFETY_UNRESOLVED))


def offer_purpose(record: dict) -> str:
    """What the offer said ABCDE would help them with, or "" when no offer said."""
    return record.get(OFFER_PURPOSE) or ""


def set_aside(record: dict) -> bool:
    """Whether an offer in this conversation was moved past without starting."""
    return bool(record.get(SET_ASIDE))


def went_on_without(record: dict) -> bool:
    """Whether they were offered a framework and went on without it (Keep chatting, the same in their own words, or a
    no), and none has run since."""
    return offer_made(record) and (set_aside(record) or bool(declined(record))) and not finished(record)


def offer_kept(record: dict) -> bool:
    """Whether the open offer was already kept open once after an answer that was neither a label nor a clear no."""
    return bool(record.get(OFFER_KEPT))


def offer_unkept(record: dict) -> dict:
    """The record with no offer kept open: after any turn that did not keep one open."""
    return {key: value for key, value in record.items() if key != OFFER_KEPT}


def stepped_back(record: dict) -> bool:
    """Whether the conversation already stepped back to understand once."""
    return bool(record.get(STEPPED_BACK))


def unresolved_heard(record: dict) -> bool:
    """Whether, since the step back, a reply already stayed with their answer about what is still unresolved."""
    return bool(record.get(UNRESOLVED_HEARD))


def felt_better(record: dict) -> bool:
    """Whether they already said, at the framework's feelings check, that they feel better."""
    return bool(record.get(FELT_BETTER))


def steps_refused(record: dict) -> bool:
    """Whether code refused the last reply's move to practical steps."""
    return bool(record.get(STEPS_REFUSED))


def concluded(record: dict) -> bool:
    """Whether the conclusion was given in this conversation."""
    return bool(record.get(CONCLUDED))


def plan_agreed(record: dict) -> bool:
    """Whether a plan agreed in this conversation still waits for how they feel about it to be asked."""
    return bool(record.get(PLAN_AGREED))


def unsettled(record: dict) -> bool:
    """Whether the conversation went back to practical after an answer to how they feel that did not settle them."""
    return bool(record.get(UNSETTLED))


def close_shown(record: dict) -> bool:
    """Whether the closing buttons were shown in this conversation: under the conclusion, or under a wish to stop."""
    return bool(record.get(CLOSE_SHOWN)) or concluded(record)


def declined(record: dict) -> list[str]:
    """The frameworks declined in this conversation, offered again only when they ask for one."""
    return list(record.get(DECLINED) or [])


def finished(record: dict) -> list[str]:
    """The frameworks whose set ended in this conversation, worked through or ended as not helping."""
    return list(record.get(FINISHED) or [])


def unhelped(record: dict) -> list[str]:
    """The frameworks whose set ended because it was not helping, offered again only when they ask for one."""
    return list(record.get(UNHELPED) or [])


def stopped_at(record: dict) -> dict[str, str]:
    """The frameworks an ask for practical help ended before the last stage, each with the stage it stopped at."""
    return dict(record.get(STOPPED_AT) or {})


def completed(record: dict) -> list[str]:
    """The frameworks worked through to the feelings check, after which no framework is offered."""
    return [framework_id for framework_id in finished(record) if framework_id not in unhelped(record)]


def belief_shown(record: dict) -> str:
    """The belief or troubling thought Mani's last reply recorded from their words, or "" when it recorded none."""
    return record.get(BELIEF_SHOWN) or ""


def unfit_last(record: dict) -> bool:
    """Whether Mani's last reply said the framework would not help them now."""
    return bool(record.get(UNFIT_LAST))


def offer_held(record: dict) -> int:
    """How many replies in a row held back an offer that was due."""
    return int(record.get(OFFER_HELD) or 0)


def areas_unknown(record: dict) -> list[str]:
    """The areas Mani's last reply reported it does not know yet, or none."""
    return list(record.get(AREAS_UNKNOWN) or [])


def offer_considered(record: dict) -> int:
    """How many replies were told what is unknown, to consider while the offer was due."""
    return int(record.get(OFFER_CONSIDERED) or 0)


def with_areas_unknown(record: dict, unknown: list[str]) -> dict:
    """The record with the areas this reply reported unknown; they replace what the reply before reported."""
    after = {key: value for key, value in record.items() if key != AREAS_UNKNOWN}
    return {**after, AREAS_UNKNOWN: unknown} if unknown else after


def with_offer_held(record: dict, due: bool, *, considered: bool = False) -> dict:
    """The record after a reply written while the offer was due (`due`) counts one more reply that held it, unless
    the reply was told what is unknown to consider (`considered`), which is counted apart, OFFER_CONSIDERED_MOST
    times at most; a reply written while the offer was not due clears the counts."""
    after = {key: value for key, value in record.items() if key not in (OFFER_HELD, OFFER_CONSIDERED)}
    if not due:
        return after
    so_far = offer_considered(record)
    if considered and so_far < OFFER_CONSIDERED_MOST:
        return {**after, OFFER_HELD: offer_held(record), OFFER_CONSIDERED: so_far + 1}
    return {**after, OFFER_HELD: offer_held(record) + 1, **({OFFER_CONSIDERED: so_far} if so_far else {})}


def with_belief(record: dict, belief: str, unfit: bool) -> dict:
    """The record with what this reply recorded of their belief and of the framework not helping now; each replaces
    what the reply before recorded."""
    after = {key: value for key, value in record.items() if key not in (BELIEF_SHOWN, UNFIT_LAST)}
    if shown := _clip(belief, BELIEF_CHARS):
        after[BELIEF_SHOWN] = shown
    if unfit:
        after[UNFIT_LAST] = True
    return after


def on_ask_only(record: dict) -> bool:
    """Whether an offer comes only when they ask for the framework: after one was set aside, declined, or ended as
    not helping."""
    return set_aside(record) or bool(declined(record)) or bool(unhelped(record))


def library(record: dict) -> str | None:
    """The library section the conversation is closest to, or None while no reply has named one."""
    return record.get(LIBRARY)


def replies(record: dict) -> list[dict]:
    """The replies kept, oldest first, each as {"q": the question or "", "intent": what it was for, "open_chat": whether
    it was in the open chat, "move", "gist", "opens": its first words}, with "feeling" when its acknowledgement
    named how their experience feels, and "answer" once their next message answered the question."""
    return list(record.get(REPLIES) or [])


def opening_words(text: str) -> str:
    """A reply's first OPENING_WORDS words, without the punctuation that ends them."""
    return " ".join(text.split()[:OPENING_WORDS]).rstrip(".,!?;:")


def with_answer(record: dict, answer: str) -> dict:
    """The record with the gist of their answer set on the last reply's question, when it asked one not yet answered;
    otherwise the record as it was."""
    kept = replies(record)
    answer = _clip(answer, GIST_CHARS)
    if not answer or not kept or not kept[-1].get("q") or kept[-1].get("answer"):
        return record
    return {**record, REPLIES: [*kept[:-1], {**kept[-1], "answer": answer}]}


def with_reply(record: dict, *, question: str, intent: str, open_chat: bool, move: str, gist: str, text: str,
               feeling: str = "") -> dict:
    """The record with this reply added, keeping the latest REPLIES_KEPT. `feeling`: the word its acknowledgement
    used for how their experience feels, when it used one."""
    move = move.strip().lower()
    entry = {"q": question, "intent": intent, "open_chat": open_chat, "move": move if move in MOVES else "other",
             "gist": _clip(gist, GIST_CHARS), "opens": opening_words(text)}
    if named := _clip(feeling, FEELING_CHARS).lower():
        entry["feeling"] = named
    return {**record, REPLIES: [*replies(record), entry][-REPLIES_KEPT:]}


def return_check(record: dict, pause_id: str, state: str) -> dict:
    """The record with the question about pause `pause_id` at `state`: asked, checking, clarifying, answered or
    open."""
    return {**record, RETURN_CHECK: {"pause": pause_id, "state": state}}


def return_check_pause(record: dict, *, state: str | None = None) -> str | None:
    """The pause the record's return check is about, or None; with `state`, only while it stands at that state."""
    check = record.get(RETURN_CHECK) or {}
    return check.get("pause") if state is None or check.get("state") == state else None



def people(record: dict) -> list[dict]:
    """The people kept, each as {"called": how they name them, "relation": who they are to them, "told": what they
    said about them}."""
    return list(record.get(PEOPLE) or [])


def events(record: dict) -> list[dict]:
    """The events kept, each as {"what": what happened or will, "when": past, now, upcoming or unsaid}."""
    return list(record.get(EVENTS) or [])


def _clip(text: str, limit: int) -> str:
    folded = " ".join((text or "").split())
    return folded if len(folded) <= limit else folded[:limit - 1].rstrip() + "…"


def bounded_people(given: list[dict]) -> list[dict]:
    """The people as the reply gave them, the latest PEOPLE_KEPT with a name, each cut to its bounds."""
    kept = [{"called": _clip(p.get("called", ""), NAME_CHARS), "relation": _clip(p.get("relation", ""), NAME_CHARS),
             "told": _clip(p.get("told", ""), LINE_CHARS)} for p in given]
    return [p for p in kept if p["called"]][-PEOPLE_KEPT:]


def bounded_events(given: list[dict]) -> list[dict]:
    """The events as the reply gave them, the latest EVENTS_KEPT that say something, each cut to its bounds, with a
    when outside the four read as unsaid."""
    kept = [{"what": _clip(e.get("what", ""), LINE_CHARS),
             "when": e.get("when") if e.get("when") in WHEN else "unsaid"} for e in given]
    return [e for e in kept if e["what"]][-EVENTS_KEPT:]


def with_outcomes(record: dict, *, notes: str | None, people: list[dict], events: list[dict], declined: list[str],
                  finished: list[str], library: str | None = None, unhelped: list[str] | None = None,
                  stopped: dict[str, str] | None = None) -> dict:
    """The record with this turn's outcomes. The reply rewrites its people and events whole each turn, so they replace
    what is stored; `notes=None`, `library=None`, `unhelped=None` and `stopped=None` keep what is already stored."""
    after = {**record, PEOPLE: bounded_people(people), EVENTS: bounded_events(events), DECLINED: declined,
             FINISHED: finished}
    if stopped is not None and stopped != stopped_at(record):
        after[STOPPED_AT] = stopped
    if notes is not None:
        after[NOTES] = notes
    if library is not None:
        after[LIBRARY] = library
    if unhelped is not None:
        after[UNHELPED] = unhelped
    return after
