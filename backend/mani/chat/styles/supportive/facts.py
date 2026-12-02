# ABOUTME: What one turn tells the model: the system prompt (mani.md, its style's file, the framework guide, the person) and the facts
# ABOUTME: block sent after their message. Facts only; what code would refuse is said here, before the reply.

from __future__ import annotations

import datetime as dt

from mani.chat.framework.techniques import STEPS, Registry
from mani.chat.safety.facts import (
    END_CHECK_ASKED,
    HELD_STAGE,
    pause_lines,
    worry_line,
)
from mani.chat.safety.pause import ReturnCheck
from mani.chat.safety.state import State
from mani.chat.styles.supportive.composer import summary_layer, user_context
from mani.chat.styles.supportive.framework import (
    FIRST_STAGE_OPENING,
    line_of,
    stages_of,
)
from mani.chat.styles.supportive.offers import OFFER_FROM_MESSAGE
from mani.chat.styles.supportive.style import Style
from mani.chat.thread import record as rec
from mani.db.threads import TurnContext
from mani.models.rows import TechniqueState
from mani.prompts import cache

NO_OFFER = "You cannot offer a set of questions in this reply: never ask whether they would like to try one."


def framework_guide(registry: Registry) -> str:
    """Each active framework: when it fits, when never to offer it, and each stage's line, purpose and when it is
    answered."""
    parts = ["# The sets of questions"]
    for framework in (registry.get(fid) for fid in registry.ids):
        fits = " ".join(((framework.activation or {}).get("central_indication") or "").split())
        lines = [f"## {framework.name} (id: {framework.id})", framework.summary, f"It fits when: {fits}"]
        if never := (framework.activation or {}).get("contraindications"):
            lines += ["Never offer it when:", *(f"- {' '.join(line.split())}" for line in never)]
        lines.append("Stages, in order:")
        for stage_id in stages_of(framework):
            stage = framework.stages.get(stage_id) or {}
            lines.append(f"- `{stage_id}`. Line: \"{line_of(framework, stage_id)}\" Purpose: {stage.get('purpose', '')} "
                         f"Answered when: {stage.get('ready_when', '')}")
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def system_prompt(config: cache.Config, ctx: TurnContext, style: Style, *, summary_due: bool) -> str:
    """mani.md, the conversation's style file and no other, the framework guide, what is known of the person, and the
    summary once messages left the window."""
    parts = [
        config.require("mani").content,
        config.require(style.prompt).content,
        framework_guide(config.registry),
        user_context(ctx.profile),
        summary_layer(ctx.summary) if summary_due else None,
    ]
    return "\n\n".join(part for part in parts if part)


def facts(
    ctx: TurnContext, config: cache.Config, *, record: dict, style: Style, running: TechniqueState | None,
    open_offer: TechniqueState | None, event: str | None, wants_title: bool, return_check: ReturnCheck | None,
    answering_return: str | None, end_check_asked: bool, holding: bool, person_messages: int, state: State,
    answer_words: list[int] = (), since_last_reply: dt.timedelta | None = None, in_set: bool = False,
    now: dt.datetime | None = None, zone_known: bool = False,
) -> str:
    """What this reply needs to know that the conversation does not show. `holding`: the turn is held for safety, so
    code moves, starts and offers nothing, and nothing here invites it. `in_set`: a set of questions runs or may start
    on this reply. The rules for the moment the conversation is in follow the facts (`situation_rules`)."""
    lines = [f"Their style: {style.label}.", *position_lines(person_messages, answer_words, since_last_reply),
             *date_lines(now, zone_known)]
    if (step := rec.where(record)) in rec.STEPS:
        lines.append(f"After your last reply you judged the conversation at step {list(rec.STEPS).index(step) + 1} of "
                     f"{len(rec.STEPS)}: {rec.STEPS[step]}.")
    if notes := record.get(rec.NOTES):
        lines.append(f"Your notes from your last turn: {notes}")
    if running is not None and (framework := config.registry.get(running.framework_id)):
        # Their answers since the stage began: the reply that opened it set the count this message follows.
        answers = max(1, (ctx.thread.message_count - running.at_message_count) // 2 + 1)
        lines.append(running_line(framework, running.phase, held=holding, answers=answers))
    elif not holding:
        lines += question_lines(rec.questions(record))
    if made := rec.points(record):
        lines.append(f"Points you have already made to them, oldest first: {'; '.join(made)}. Never make any of them "
                     "again, in any words, unless their latest message brings it up itself.")
    if open_offer is not None and not holding and (framework := config.registry.get(open_offer.framework_id)):
        lines.append(offer_line(framework, open_offer.phase))
    if declined := rec.declined(record):
        lines.append(f"They declined in this conversation: {', '.join(declined)}. Never offer these again.")
    if finished := rec.finished(record):
        lines.append(f"They finished in this conversation: {', '.join(finished)}. Never offer a set again. The set is done, so if they ask "
            "for help finding words for what they understood, build it with them out of their own words and never refuse it.")
    if finished and running is None and not holding:
        lines += close_lines(rec.close(record), config.library)
    if worry := worry_line(state):
        lines.append(worry)
    blocked = (running is not None or open_offer is not None or finished or holding or state is not State.CLEAR
               or person_messages < OFFER_FROM_MESSAGE or rec.distress(record))
    if blocked:
        lines.append(NO_OFFER)
    lines += pause_lines(ctx, return_check, answering_return)
    if end_check_asked:
        lines.append(END_CHECK_ASKED)
    if event:
        lines.append(event)
    if wants_title:
        lines.append("Give this conversation a title.")
    told = facts_block(lines)
    rules = situation_rules(config, style, in_set=in_set,
                            offering=not holding and (not blocked or open_offer is not None)
                            and not (rec.distress(record) and open_offer is None),
                            after_set=bool(finished) and running is None and not holding,
                            distress=rec.distress(record) and not holding)
    return "\n\n".join([told, *rules])


def situation_rules(config: cache.Config, style: Style, *, in_set: bool, offering: bool, after_set: bool,
                    distress: bool = False) -> list[str]:
    """The rules for the moment the conversation is in, each shared and then this style's own, sent with the facts
    only while they apply, so the rest of the conversation never carries them: how a set goes while one runs or may
    start, how to offer one while an offer may be made or is open, and what comes after a set once one has finished."""
    rows = [*(("mani_set", style.set_prompt) if in_set else ()),
            *(("mani_offer", style.offer_prompt) if offering else ()),
            *(("mani_after_set", style.after_prompt) if after_set else ()),
            *(("mani_distress",) if distress else ())]
    return [config.require(row).content for row in rows]


def position_lines(person_messages: int, answer_words, since_last_reply: dt.timedelta | None) -> list[str]:
    """Where the conversation stands, as code counts it: which of their messages this is, how long ago Mani last
    replied, and how many words their latest messages had. Facts only: what they mean is the reply's judgment."""
    lines = [f"This is their message {person_messages} in this conversation (the style they tapped is not counted)."]
    if since_last_reply is not None:
        lines.append(f"Your last reply was sent {_ago(since_last_reply)} ago.")
    if answer_words:
        lines.append("How many words their latest messages had, oldest first: "
                     f"{', '.join(str(n) for n in answer_words)}.")
    return lines


def date_lines(now: dt.datetime | None, zone_known: bool) -> list[str]:
    """Today's date and weekday where they are, so a day they name is read as past or still ahead. Without their time
    zone the date is UTC's, and the line says theirs may differ."""
    if now is None:
        return []
    day = f"{now:%A, %B} {now.day}, {now:%Y}"
    return [f"Today is {day}, where they are." if zone_known else f"Today is {day} in UTC; their own date may differ."]


def _ago(gap: dt.timedelta) -> str:
    """A gap in the largest whole unit that fits it: "3 days", "1 hour", "less than a minute"."""
    seconds = max(0, int(gap.total_seconds()))
    for size, unit in ((86400, "day"), (3600, "hour"), (60, "minute")):
        if seconds >= size:
            count = seconds // size
            return f"{count} {unit}" if count == 1 else f"{count} {unit}s"
    return "less than a minute"


def question_lines(kept: list[dict]) -> list[str]:
    """What Mani asked in the open chat and what each question was for, and how many replies in a row asked one."""
    asked = [entry for entry in kept if entry.get("q")]
    lines = []
    if asked:
        listed = "; ".join(f"[{entry.get('intent') or 'unsaid'}] \"{entry['q']}\"" for entry in asked)
        lines.append(f"The questions you asked in this conversation, oldest first, with what each was for: {listed}. "
                     "Never ask again for something they answered, even in new words.")
    # A reply that gave a list of possibilities or a reading ends the run: the next one asks something concrete instead.
    run = next((i for i, entry in enumerate(reversed(kept)) if not entry.get("q") or entry.get("move")), len(kept))
    last = kept[-1] if kept else {}
    if last.get("move") == "possibilities":
        lines.append("Your last reply offered possibilities. Offer no list now and no reading of what they feel: whatever "
                     "they answered, even \"all of them\" or \"yes\", ask one plain question about the next thing you "
                     "need, built on their own words.")
    elif last.get("move") == "push":
        lines.append("Your last reply gave a reading. Give no new reading now: take what they said next as it is.")
    elif kept:
        lines.append("Your last reply asked nothing." if run == 0 else
                     "Your last reply ended on a question." if run == 1 else f"Your last {run} replies each ended on a question.")
    if last.get("off"):
        lines.append("Your last question did not rest on their own words. Ask one that does.")
    return lines


def facts_block(lines: list[str]) -> str:
    """The facts as the model reads them, after their message."""
    return "Facts for this reply (never mention them):\n" + "\n".join(f"- {line}" for line in lines)


def offer_line(framework, phase: str | None) -> str:
    """Where the open offer stands: at the lead-in code adds the five steps after the reply; after them, a clear yes
    starts the set."""
    if phase == STEPS:
        return (f"{framework.name}'s five steps are showing (id {framework.id}). A clear yes in their words starts it: "
                f"set stage to its first stage and open it with {FIRST_STAGE_OPENING}. A clear no: set action to stop.")
    return (f"Your last reply was the lead-in to {framework.name} (id {framework.id}). A clear yes in their words begins "
            f"it at once: set stage to its first stage and open it with {FIRST_STAGE_OPENING}. Anything else, such as a "
            "question about it: answer in a sentence or two and do not begin it; its five steps follow your reply, added "
            "by code. A clear no: set action to stop.")


def close_lines(close: str | None, library) -> list[str]:
    """Where the close after a finished framework stands, and the library a conclusion recommends from."""
    if close == rec.CONCLUDED:
        return ["You already gave the conclusion and its buttons. Never conclude again: carry on with them."]
    lines = [{None: "You have not asked how they feel since the framework, so you cannot conclude yet. When the practical "
                    "plan is set, ask, and set action to check.",
              rec.CHECK_ASKED: "Your last reply asked how they feel now; this message answers it.",
              rec.CHECK_ANSWERED: "They answered how they feel earlier; ask again only if something has changed since."}[close]]
    if close in (rec.CHECK_ASKED, rec.CHECK_ANSWERED) and library:
        listed = "; ".join(f"{item.title} ({item.type or 'exercise'}, {item.category})" for item in library)
        lines.append(f"The library, for the one resource a conclusion recommends by its exact title: {listed}.")
    return lines


def running_line(framework, phase: str | None, *, held: bool, answers: int = 1) -> str:
    stages = stages_of(framework)
    at = stages.index(phase) if phase in stages else 0
    if held:
        after = HELD_STAGE
    elif at + 1 < len(stages):
        after = (f" If its purpose is met, move to `{stages[at + 1]}` and say its line: "
                 f"\"{line_of(framework, stages[at + 1])}\". Never move further than that.")
    else:
        after = (" It is the last stage: when they have taken up a new belief, acknowledge it and set action to finish, "
                 "or to check when you ask how they feel now.")
    stage = framework.stages.get(stages[at]) or {}
    return (f"{framework.name} is running. You are on stage `{stages[at]}`, stage {at + 1} of {len(stages)} (its line, "
            f"already said: \"{line_of(framework, stages[at])}\"). What it is for: {stage.get('purpose', '')} It is "
            f"answered when: {stage.get('ready_when', '')} Their answers on this stage so far, this one included: "
            f"{answers}. Stay on it while it helps.{after}")
