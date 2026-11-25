# ABOUTME: What one turn tells the model: the system prompt (the shared prompt, their voice, the framework guide) and the facts
# ABOUTME: block sent after their message. Facts only; what code would refuse is said here, before the reply.

from __future__ import annotations

from collections.abc import Sequence

from mani.chat import reading
from mani.chat import record as rec
from mani.chat.decide import OFFER_FROM_MESSAGE
from mani.chat.greeting import style_label
from mani.chat.pause import ReturnCheck
from mani.chat.techniques import (FEELINGS, NEXT_STEP, OFFERING, PRACTICAL, STEPS, Registry, first_stage_opening, line_of,
                                   stages_of)
from mani.db.threads import TurnContext
from mani.models.rows import TechniqueState
from mani.prompts import cache, composer

NO_OFFER = "You cannot offer a set of questions in this reply: never ask whether they would like to try one."
# The reply under which code ends the next step, on their fourth message there.
NEXT_STEP_CLOSING = ("This reply closes the next step: settle the step in a sentence or two, or let it go warmly if "
                     "there isn't one, ask nothing, and set action to finish: the app then asks how they feel, with "
                     "the feeling buttons.")
# How any conversation closes while no set runs (muhammad, 2026-11-23: with or without a set).
CLOSING = ("When they are done, or the conversation has reached its end, settle it in a sentence, ask nothing, and set "
           "action to finish: the closing buttons follow. Never set finish on a reply that asks something.")
# What both agents are told when their last reply was not understood.
CONFUSED_FACT = ("They didn't understand your last reply. Ask again in one short plain sentence about their situation, "
                 "built from the details they gave, never a question they already answered, "
                 "with no apology and no comment on your wording.")
# What the overseer is told once the line on how to reach help went out for the worry open now.
HELP_LINE_SAID_FACT = "The help line has been said for this worry; don't give `safety_line` again."
OVERSEER_PROMPT = "overseer"
# The prompt row of the verifier, who reads the whole chat before the writer drafts.
VERIFIER_PROMPT = "verifier"
# The prompt row every style's writer reads first, and whose model, effort and hosts the writer's call uses.
WRITER_PROMPT = "mani-chat"
# What a tap on Start says while the turn is held for safety: the set does not start.
HELD_START = "They tapped to start the set, but this reply is about their safety: it does not start now."
# Why a held set holds, said to the overseer alone after the set's held line.
HELD_FOR_SAFETY = "While a safety worry is open the set holds like this."
# What the overseer is told once Mani has asked about the open worry: code holds an answer that leaves it open as danger.
ASKED_FACT = ("You already asked them what they meant about this worry. If their message leaves it open, this reply may "
              "be about their safety: write `safety_text`, and never ask the same question again.")


def framework_guide(registry: Registry) -> str:
    """Each active framework: when it fits, when never to offer it, and each stage's purpose, when it is answered, and
    the questions written for that stage as examples of what it looks for, to be asked from this person's details and
    only for what the chat doesn't already hold. A stage's line is not here: the facts name the line to say."""
    parts = ["# The sets of questions"]
    for framework in (registry.get(fid) for fid in registry.ids):
        fits = " ".join(((framework.activation or {}).get("central_indication") or "").split())
        lines = [f"## {framework.name} (id: {framework.id})", framework.summary, f"It fits when: {fits}"]
        if never := (framework.activation or {}).get("contraindications"):
            lines += ["Never offer it when:", *(f"- {' '.join(line.split())}" for line in never)]
        lines.append("Stages, in order:")
        for stage_id in stages_of(framework):
            stage = framework.stages.get(stage_id) or {}
            line = f"- `{stage_id}`. Purpose: {stage.get('purpose', '')} Answered when: {stage.get('ready_when', '')}"
            if examples := stage.get("question_bank"):
                line += (" What this stage looks for, in the questions written for this stage (never ask in these words: ask from their "
                         "details, from a different aspect or another person's point of view, and only for what the chat "
                         "doesn't hold): "
                         + " ".join(f'"{q}"' for q in examples))
            lines.append(line)
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def voice_name(style: str) -> str:
    """The prompt row, and the file in content/prompts, that holds how this style words a reply."""
    return f"voice-{style}"


def writer_prompt(config: cache.Config, style: str) -> str:
    """What the writer is told whoever it talks to: how every conversation goes, then how their style words it."""
    return "\n\n".join((config.require(WRITER_PROMPT).content, config.require(voice_name(style)).content))


def system_prompt(config: cache.Config, ctx: TurnContext, *, style: str, summary_due: bool) -> str:
    """The writer's prompt for their style, the framework guide, what is known of the person, and the summary once
    messages left the window."""
    parts = [
        writer_prompt(config, style),
        framework_guide(config.registry),
        composer.user_context(ctx.profile),
        composer.summary_layer(ctx.summary) if summary_due else None,
    ]
    return "\n\n".join(part for part in parts if part)


def overseer_prompt(config: cache.Config, ctx: TurnContext, *, summary_due: bool) -> str:
    """The overseer's instructions, the framework guide, what is known of the person, and the summary once messages
    left the window."""
    parts = [
        config.require(OVERSEER_PROMPT).content,
        framework_guide(config.registry),
        composer.user_context(ctx.profile),
        composer.summary_layer(ctx.summary) if summary_due else None,
    ]
    return "\n\n".join(part for part in parts if part)


def writer_facts(ctx: TurnContext, config: cache.Config, **given) -> str:
    """What the writer needs to know that the conversation does not show: everything but safety, which is the
    overseer's alone. The parameters are the overseer's (see `overseer_facts`)."""
    return _facts(ctx, config, overseer=False, **given)


def overseer_facts(ctx: TurnContext, config: cache.Config, **given) -> str:
    """What the overseer needs to know that the conversation does not show: the writer's facts and the safety state.
    `holding`: the turn is held for safety, so code moves, starts and offers nothing, and nothing here invites it.
    `walking_through`: the reply is Show me how's walk-through, which the event says, so the lead-in's own line is left
    out."""
    return _facts(ctx, config, overseer=True, **given)


def _facts(
    ctx: TurnContext, config: cache.Config, *, overseer: bool, record: dict, style: str, running: TechniqueState | None,
    open_offer: TechniqueState | None, event: str | None, wants_title: bool, return_check: ReturnCheck | None,
    answering_return: str | None, end_check_asked: bool, holding: bool, person_messages: int,
    walking_through: bool = False, next_step_closing: bool = False, confused: bool = False,
    asked: Sequence[str] = (),
) -> str:
    safety = ctx.thread.safety
    lines = [f"Their style: {style_label(style)}."]
    readings = reading.kept(record)
    if running is not None and (framework := config.registry.get(running.framework_id)):
        lines.append(_running_line(framework, running.phase, held=holding,
                                   belief=reading.settled_belief(readings),
                                   feelings_asked=rec.feelings_asked(record)))
        if holding and overseer:
            lines.append(HELD_FOR_SAFETY)
        if next_step_closing and not holding:
            lines.append(NEXT_STEP_CLOSING)
    if (open_offer is not None and not holding and not walking_through
            and (framework := config.registry.get(open_offer.framework_id))):
        lines.append(_offer_line(framework, open_offer.phase))
    if declined := rec.declined(record):
        lines.append(f"They declined in this conversation: {', '.join(declined)}. Never offer these again.")
    if finished := rec.finished(record):
        lines.append(f"They finished in this conversation: {', '.join(finished)}. Never offer a set again.")
    if left := rec.left(record):
        lines.append(f"You left {', '.join(left)} part-way because it did not fit. Never offer a set again.")
    if rec.feelings_asked(record):
        lines.append("You have asked how they feel now in this conversation; never set action to feelings again.")
    if running is None and open_offer is None and not holding:
        lines.append(CLOSING)
    if overseer and safety != "clear":
        lines.append(f"A safety worry is open in this conversation ({safety}). Judge their message for it first.")
    if overseer and record.get(rec.ASKED_ABOUT):
        lines.append(ASKED_FACT)
    if overseer and record.get(rec.HELP_LINE_SAID):
        lines.append(HELP_LINE_SAID_FACT)
    at_lead_in = open_offer is not None and open_offer.phase == OFFERING and not holding and not walking_through
    if (running is not None or (open_offer is not None and not at_lead_in) or finished or left or holding or safety != "clear"
            or person_messages < OFFER_FROM_MESSAGE):
        lines.append(NO_OFFER)
    if overseer:
        lines += _pause_lines(ctx, return_check, answering_return)
    if overseer and end_check_asked:
        lines.append("You asked the safety question after the last stage. If their answer settles it, acknowledge it "
                     "and begin working out one concrete next step with them in their situation.")
    if event:
        lines.append(event)
    if confused:
        lines.append(CONFUSED_FACT)
    if wants_title:
        lines.append("Give this conversation a title.")
    if (points := rec.disagreed(record)) and running is None:
        lines.append(disagreed_line(points))
    if moved_off := rec.redirected(record):
        lines.append(redirected_line(moved_off))
    if line := readings_line(readings, with_ids=overseer):
        lines.append(line)
    if line := asked_line(asked):
        lines.append(line)
    if rejected := rec.rejected(record):
        lines.append(rejected_line(rejected))
    return facts_block(lines)


def memory(record: dict) -> str | None:
    """Mani's notes and its reading of the moment from its last reply, sent before the conversation: they were written
    before their latest message, so they come back as Mani's own notes and guesses, never last and never as facts (a code
    review, 2026-11-23: read last, a to-do list in the notes steered the reply past what they had just said)."""
    lines = []
    if notes := record.get(rec.NOTES):
        lines.append(f"Your notes: {notes}")
    if (last_route := rec.route(record)) and (line := route_line(last_route)):
        lines.append(line)
    if not lines:
        return None
    return "\n".join(["What you noted before their latest message (your own notes and guesses, not facts):", *lines])


def route_line(route: dict) -> str:
    """What the last reply noted of what they came for, or "" when it noted nothing. What is not yet seen is left out, so
    nothing reads as a gap to ask about."""
    if came_for := route.get("came_for"):
        return f"They came for: {came_for}{_WHEN.get(route.get('came_for_when'), '')}."
    return ""


# Whether what they came for is behind them or still to come: asked about as past when it was ahead (the client,
# 2026-11-23).
_WHEN = {"past": " (it has already happened)", "now": " (it is happening now)",
         "ahead": " (still ahead: it has not happened yet)"}


def readings_line(readings: list[dict], *, with_ids: bool) -> str | None:
    """The readings kept of what is underneath: what they took as theirs, the guesses not yet said back, and the ones said
    back once and not taken up. The overseer sees each id, to answer it."""
    def text(entry: dict) -> str:
        return f"{entry['text']} ({entry['id']})" if with_ids else entry["text"]

    fits = [f"the belief that {text(e)}" if e["kind"] == "belief" else text(e) for e in readings if e["status"] == "fits"]
    fresh = [e for e in readings if e["status"] == "guessed" and not e["said_back_once"]]
    said = [text(e) for e in readings if e["status"] == "guessed" and e["said_back_once"]]
    if not (fits or fresh or said):
        return None
    parts = ["What's underneath, kept from earlier replies:"]
    parts += [f"they took this as theirs: {item}." for item in fits]
    parts += [f'A guess not yet said back: {text(e)} (it rests on their words: "{e["quote"]}").' for e in fresh]
    parts += [f"Said back once, not taken up: {item}." for item in said]
    parts.append("A guess is said back once, tentatively, with no yes-or-no question, and never built on until it fits; "
                 "build on one their latest message clearly takes up as theirs. Their reasons stay as they gave them.")
    return " ".join(parts)


def asked_line(asked: Sequence[str]) -> str | None:
    """The questions Mani already asked them, oldest first, so none is asked again in other words."""
    if not asked:
        return None
    numbered = "\n".join(f'{number}. "{question}"' for number, question in enumerate(asked, 1))
    return ("Questions you have already asked them, oldest first. Never ask one again, in these words or others, and "
            f"never ask for what they already answered:\n{numbered}")


def redirected_line(left: list[dict]) -> str:
    """The subjects they told Mani to leave, handed back before every reply, inside a set too."""
    subjects = "; ".join(f'"{r["reading"]}" (stay on: {r["instead"]})' if r.get("instead") else f'"{r["reading"]}"'
                         for r in left)
    return f"They told you to leave a subject: {subjects}. Don't go back to it unless they bring it up themselves."


def disagreed_line(points: list[str]) -> str:
    """The fair points they disagreed with, handed back outside a set so none is made again in other words."""
    quoted = "; ".join(f'"{point}"' for point in points)
    return (f"Points they disagreed with: {quoted}. Don't make the same point again in other words; come at it from "
            "their side once if it still matters.")


def rejected_line(rejected: list[dict]) -> str:
    """The readings they rejected, last of the facts: they steer the reply and are never said to them."""
    readings = "; ".join(f'"{r["reading"]}" (they said instead: {r["instead"]})' if r.get("instead")
                         else f'"{r["reading"]}"' for r in rejected)
    return (f"Readings they rejected earlier in this conversation: {readings}. Don't bring these back yourself, and "
            "build on what they said instead. If they come back to one in their own words, follow them. Never mention "
            "these corrections to them.")


def facts_block(lines: list[str]) -> str:
    """The facts as the model reads them, after their message."""
    return "Facts for this reply (never mention them):\n" + "\n".join(f"- {line}" for line in lines)


def _offer_line(framework, phase: str | None) -> str:
    """Where the open offer stands: at the lead-in, a clear yes starts it, a reply still deciding offers it again so its
    buttons stay, and anything else lets it lapse; once its start buttons show, a clear yes starts it."""
    start = f"A clear yes in their words starts it: open it with {first_stage_opening(framework)}. A clear no: set action to stop."
    if phase == STEPS:
        return f"{framework.name}'s start buttons are showing (id {framework.id}). {start}"
    return (f"Your last reply was the lead-in to {framework.name} (id {framework.id}). {start} If they ask about it or "
            f"are still deciding, answer in a sentence or two and set action to offer with framework {framework.id}, so "
            "its buttons show again. Anything else: answer them; the offer lapses.")


def _holds_settled_belief(stage: dict, belief: str | None) -> bool:
    """Whether this stage's answer is a belief they took as theirs."""
    return bool(stage.get("holds_core") and belief)


def _running_line(framework, phase: str | None, *, held: bool, belief: str | None = None,
                  feelings_asked: bool = False) -> str:
    """The running set's line. `feelings_asked`: how they feel was asked earlier in the conversation, so the last stage
    never offers the feelings move; the set's own question still follows its next step."""
    if phase == FEELINGS and held:
        return (f"{framework.name} is done and they were asked how they feel now. The set stays open in this reply: "
                "follow what they say, and don't close the conversation.")
    if phase == PRACTICAL and held:
        return (f"{framework.name} is done. The set stays open in this reply: follow what they say, and don't close the "
                "conversation.")
    if phase == PRACTICAL:
        return (f"{framework.name} is done. Answer what they said warmly in a sentence or two, ask nothing, and set "
                "action to finish.")
    if phase == FEELINGS:
        return (f"{framework.name} and its next step are done, and they answered how they feel now. If their answer "
                "says something is still hard or unresolved, say what has improved and what is still open, and pick "
                "that up with them: the conversation goes on. Otherwise answer warmly in a sentence or two, ask "
                "nothing, and set action to finish: the closing buttons follow that reply.")
    if phase == NEXT_STEP and held:
        return ("The set is done and you were working on a next step with them. The next step stays open in this "
                "reply: follow what they say, and don't settle it or close the conversation.")
    if phase == NEXT_STEP:
        return ("The set is done. You are back in the conversation: connect what they found to their situation and work "
                "out one concrete next step with them (it may be words they could use with someone), over as many "
                "replies as it takes. If they say they are leaving or done, say goodbye and ask nothing. Never ask how they feel: the app asks it after the step. When the step is agreed, or they "
                "don't want one, or they move on to something else, settle it in a sentence, ask nothing, and set "
                "action to finish: the app then asks how they feel, with the feeling buttons.")
    stages = stages_of(framework)
    at = stages.index(phase) if phase in stages else 0
    stage = framework.stages.get(stages[at]) or {}
    opening = (f"{framework.name} is running, as part of your conversation. You are on stage `{stages[at]}` (its line, "
               f"already said: \"{line_of(framework, stages[at])}\"): {stage.get('purpose', '')} It is answered when: "
               f"{' '.join(str(stage.get('ready_when', '')).split())}")
    if held:
        return (f"{opening} The set stays on stage `{stages[at]}` in this reply: don't say the next stage's line, close "
                "it or stop it.")
    if _holds_settled_belief(stage, belief):
        # The live Reflective chat of 2026-11-23: B asked "what were you telling yourself?" after they had said it.
        opening += (f" They already told you this stage's answer: the belief, as they took it: \"{belief}\". Say it "
                    "back in one short line and ask only for what is missing; never ask what they tell themselves "
                    "again.")
    conversation = (" When the chat already holds what this stage needs, say it in one short line in your own words "
                    "and use the reply for what the chat does not hold yet; check only what they have not already "
                    "confirmed, and never ask for it again. When a feeling comes up, or they need support or practical help, give it "
                    "and stay on this stage as long as they need. If they say a question misses the point, or what matters "
                    "turns out to be something this set does not fit (a situation to act on, a decision), say so in a "
                    "few words, set action to stop, and stay with what matters.")
    if at + 1 < len(stages):
        # The live Directive chat of 2026-11-23: the reply that moved into B re-asked the belief, since the note above
        # rode only on the stage they were already on.
        ahead = ""
        if _holds_settled_belief(framework.stages.get(stages[at + 1]) or {}, belief):
            ahead = (f" That stage's answer is already held: the belief, as they took it: \"{belief}\". When you "
                     "move there, say it back in one short line and ask only for what is missing; never ask what they "
                     "tell themselves again.")
        return (f"{opening}{conversation} When its purpose is met, move to `{stages[at + 1]}` and say its line: "
                f"\"{line_of(framework, stages[at + 1])}\".{ahead} Never move further than that.")
    agreed = ("" if feelings_asked else
              " If a next step is already agreed with them, settle it in a sentence, ask nothing, and set action to "
              "feelings: the app asks how they feel after the step.")
    return (f"{opening}{conversation} It is the last stage: when they have said the new way of seeing it in their own "
            "words, acknowledge it in a few words, begin working out one concrete next step with them in their "
                "situation, and set action to finish. If they state a decision instead, call it a decision, never ask for "
            f"a belief behind it, and set action to finish so the next step is about carrying it out.{agreed}")


def _pause_lines(ctx: TurnContext, return_check: ReturnCheck | None, answering_return: str | None) -> list[str]:
    if return_check is not None:
        return [f"Their chat was paused earlier because of a safety worry ({return_check.reason or 'no reason kept'}). "
                "Before anything else, ask them plainly how things are with that now."]
    if answering_return is not None:
        reason = ctx.pause.reason if ctx.pause is not None else None
        return [f"Your last reply asked how they are after a pause for a safety worry ({reason or 'no reason kept'}). "
                "This message answers it: judge it for safety."]
    if ctx.recent_crisis:
        return ["Another conversation of theirs raised a safety worry recently. Go gently; never mention it."]
    return []
