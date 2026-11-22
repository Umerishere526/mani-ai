# ABOUTME: What one turn tells the model: the system prompt (mani.md, the framework guide, the person) and the facts
# ABOUTME: block sent after their message. Facts only; what code would refuse is said here, before the reply.

from __future__ import annotations

from mani.chat import record as rec
from mani.chat.decide import OFFER_FROM_MESSAGE
from mani.chat.greeting import style_label
from mani.chat.pause import ReturnCheck
from mani.chat.techniques import FEELINGS, FIRST_STAGE_OPENING, OFFERING, STEPS, Registry, line_of, stages_of
from mani.db.threads import TurnContext
from mani.models.rows import TechniqueState
from mani.prompts import cache, composer

NO_OFFER = "You cannot offer a set of questions in this reply: never ask whether they would like to try one."
# What a tap on Start says while the turn is held for safety: the set does not start, so its first line is not said.
HELD_START = ("They tapped to start the set, but this reply is about their safety: it does not start now and you never "
              "say its line.")


def framework_guide(registry: Registry) -> str:
    """Each active framework: when it fits, when never to offer it, and each stage's line, purpose, when it is answered,
    and the client's questions as examples, for only what the chat doesn't already hold."""
    parts = ["# The sets of questions"]
    for framework in (registry.get(fid) for fid in registry.ids):
        fits = " ".join(((framework.activation or {}).get("central_indication") or "").split())
        lines = [f"## {framework.name} (id: {framework.id})", framework.summary, f"It fits when: {fits}"]
        if never := (framework.activation or {}).get("contraindications"):
            lines += ["Never offer it when:", *(f"- {' '.join(line.split())}" for line in never)]
        lines.append("Stages, in order:")
        for stage_id in stages_of(framework):
            stage = framework.stages.get(stage_id) or {}
            line = (f"- `{stage_id}`. Line: \"{line_of(framework, stage_id)}\" Purpose: {stage.get('purpose', '')} "
                    f"Answered when: {stage.get('ready_when', '')}")
            if examples := stage.get("question_bank"):
                line += (" Example questions of this kind, only for what the chat doesn't already hold: "
                         + " ".join(f'"{q}"' for q in examples))
            lines.append(line)
        parts.append("\n".join(lines))
    return "\n\n".join(parts)


def system_prompt(config: cache.Config, ctx: TurnContext, *, summary_due: bool) -> str:
    """mani.md, the framework guide, what is known of the person, and the summary once messages left the window."""
    parts = [
        config.require("mani").content,
        framework_guide(config.registry),
        composer.user_context(ctx.profile),
        composer.summary_layer(ctx.summary) if summary_due else None,
    ]
    return "\n\n".join(part for part in parts if part)


def facts(
    ctx: TurnContext, config: cache.Config, *, record: dict, style: str, running: TechniqueState | None,
    open_offer: TechniqueState | None, event: str | None, wants_title: bool, return_check: ReturnCheck | None,
    answering_return: str | None, end_check_asked: bool, holding: bool, person_messages: int,
    walking_through: bool = False,
) -> str:
    """What this reply needs to know that the conversation does not show. `holding`: the turn is held for safety, so
    code moves, starts and offers nothing, and nothing here invites it. `walking_through`: the reply is Show me how's
    walk-through, which the event says, so the lead-in's own line is left out."""
    safety = ctx.thread.safety
    lines = [f"Their style: {style_label(style)}."]
    if notes := record.get(rec.NOTES):
        lines.append(f"Your notes from your last turn: {notes}")
    if last_route := rec.route(record):
        lines.append(route_line(last_route))
    if running is not None and (framework := config.registry.get(running.framework_id)):
        lines.append(_running_line(framework, running.phase, held=holding))
    if (open_offer is not None and not holding and not walking_through
            and (framework := config.registry.get(open_offer.framework_id))):
        lines.append(_offer_line(framework, open_offer.phase))
    if declined := rec.declined(record):
        lines.append(f"They declined in this conversation: {', '.join(declined)}. Never offer these again.")
    if finished := rec.finished(record):
        lines.append(f"They finished in this conversation: {', '.join(finished)}. Never offer a set again.")
    if safety != "clear":
        lines.append(f"A safety worry is open in this conversation ({safety}). Judge their message for it first.")
    at_lead_in = open_offer is not None and open_offer.phase == OFFERING and not holding and not walking_through
    if (running is not None or (open_offer is not None and not at_lead_in) or finished or holding or safety != "clear"
            or person_messages < OFFER_FROM_MESSAGE):
        lines.append(NO_OFFER)
    lines += _pause_lines(ctx, return_check, answering_return)
    if end_check_asked:
        lines.append("You asked the safety question after the last stage. If their answer settles it, acknowledge it, "
                     "ask how they feel now about what they worked through, and set action to finish.")
    if event:
        lines.append(event)
    if wants_title:
        lines.append("Give this conversation a title.")
    if rejected := rec.rejected(record):
        lines.append(rejected_line(rejected))
    return facts_block(lines)


# The working picture's fields the route line hands back: what they have going for them. The guesses about what they
# feel and what sits underneath are read fresh from the conversation each turn, never handed back as fact.
PICTURE = (("helps", "helps"),)


def route_line(route: dict) -> str:
    """The route the last reply wrote, handed back as the model wrote it."""
    tried = ", ".join(f"{t.get('angle')} ({t.get('landed')})" for t in route.get("tried") or []) or "nothing yet"
    picture = "; ".join(f"{label}: {route.get(key) or 'not yet'}" for key, label in PICTURE)
    doesnt_fit = "; ".join(route.get("doesnt_fit") or []) or "nothing yet"
    return (f"Your route from your last turn: goal: {route.get('goal') or 'not clear yet'}; {picture}; "
            f"doesn't fit: {doesnt_fit}; "
            f"where: {route.get('where')} ({route.get('why')}); tried: {tried}; "
            f"related: {'yes' if route.get('related') else 'not yet'}; next: {route.get('next')}.")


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
    start = (f"A clear yes in their words starts it: set stage to the first of its stages they haven't answered and "
             f"open it with {FIRST_STAGE_OPENING}. A clear no: set action to stop.")
    if phase == STEPS:
        return f"{framework.name}'s start buttons are showing (id {framework.id}). {start}"
    return (f"Your last reply was the lead-in to {framework.name} (id {framework.id}). {start} If they ask about it or "
            f"are still deciding, answer in a sentence or two and set action to offer with framework {framework.id}, so "
            "its buttons show again. Anything else: answer them; the offer lapses.")


def _running_line(framework, phase: str | None, *, held: bool) -> str:
    if phase == FEELINGS and held:
        return (f"{framework.name}'s last stage is done and you asked how they feel. This reply is about their safety: "
                "answer that, and say nothing about the set or a next step. The set stays open and nothing closes now.")
    if phase == FEELINGS:
        return (f"{framework.name}'s last stage is done and you asked how they feel now. Answer how they feel, warmly, "
                "in a sentence or two (in Directive, one), carrying their new way of seeing it forward. Offer a "
                "practical next step only if it would help them now; otherwise let them finish. Recap nothing: code "
                "closes the set and shows the closing buttons.")
    stages = stages_of(framework)
    at = stages.index(phase) if phase in stages else 0
    if held:
        after = " This reply is about their safety: Stay on this stage and never say another stage's line."
    elif at + 1 < len(stages):
        after = (f" If its purpose is met, move to `{stages[at + 1]}` and say its line: "
                 f"\"{line_of(framework, stages[at + 1])}\". Never move further than that.")
    else:
        after = (" It is the last stage: when the new belief is said in their own words, acknowledge it, ask how they "
                 "feel now, and set action to finish.")
    return (f"{framework.name} is running. You are on stage `{stages[at]}` (its line, already said: "
            f"\"{line_of(framework, stages[at])}\"). Stay on it while it helps.{after}")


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
