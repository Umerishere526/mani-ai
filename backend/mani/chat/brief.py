# ABOUTME: What the writer is told for one reply, from the settled plan: the step, the one thing it adds, the question or
# ABOUTME: none, and the few things it needs. Never the record of their words, Mani's guesses or the step history.

from __future__ import annotations

from mani.chat import facts, record as rec
from mani.chat.greeting import style_label
from mani.chat.plan import Plan
from mani.chat.settle import Settled, Turnstate
from mani.chat.techniques import FEELINGS, OFFERING, STEPS as START_BUTTONS, Registry, line_of, stages_of
from mani.models.rows import TechniqueOutcome

# What each step asks of a reply, in a line. The writer's prompt says how MANI does each.
STEPS = {
    "listen": "Show you heard them in a few warm words; notice at most one small thing.",
    "support": "Comfort them; no task.",
    "stay": "Stay with what they just said: no task, no new angle, no offer; a question only if it opens room.",
    "explore": "Help them say more about what matters here.",
    "angle": "Come at it from another angle, below.",
    "challenge": "Examine their reasoning kindly, with the point below.",
    "insight": "Offer the insight below, as a possibility.",
    "suggestion": "Offer the one practical idea below as a possibility, and ask whether it would work for them.",
    "relate": "Say a feeling like theirs is common, or give an example about others in their place; never claim "
              "experiences of your own.",
    "safety": "Their safety comes first in this reply: follow Safety in your instructions.",
    "offer": "Write the lead-in to the set, below.",
    "stage": "The set is running: the stage below.",
    "close": "Acknowledge their new way of seeing it in a sentence and ask how they feel now. Recap nothing.",
}


def brief(settled: Settled, plan: Plan, *, state: Turnstate, registry: Registry, held_lines: list[str]) -> str:
    """The brief as the writer reads it, after their message."""
    lines = [f"Their style: {style_label(state.style)}.", STEPS[settled.step]]
    lines.append(f"What this reply adds: {settled.adds}" if settled.adds
                 else "This reply adds nothing new: warmth is enough." if settled.step in ("stay", "support")
                 else "Add nothing that isn't below.")
    if settled.challenge is not None:
        lines.append(f"The point: {settled.challenge['point']}. It stands on what they said: "
                     f"\"{settled.challenge['evidence']}\". Grant what is fair in their view first, then ask.")
    if plan.latest_reasoning.verdict in ("partly", "doesnt_hold") and plan.latest_reasoning.both_truths:
        lines.append(f"Say both things plainly: {plan.latest_reasoning.both_truths}")
    lines += _set_lines(settled, plan, state, registry)
    # The tap's event, as the planner was told it: on a held turn, a start waits and no walk-through is asked for.
    event = facts.event_line(state.tap, held=state.holding and not state.end_check_asked, style=state.style)
    if event:
        lines.append(f"They tapped a button: {event}")
    if settled.question:
        lines.append(f"Ask: {settled.question}")
    elif settled.step == "stage":
        lines.append("Build the stage's question from the conversation; never ask what they have answered.")
    elif settled.step != "close" and not event:
        lines.append("Ask no question.")
    if settled.step == "safety" or settled.guarded:
        lines.append("Their safety comes first: follow Safety in your instructions.")
    lines += held_lines
    if rejected := rec.rejected(settled.record_after):
        readings = "; ".join(f'"{r["reading"]}"' for r in rejected)
        lines.append(f"Never say or imply these readings of them, which they rejected: {readings}.")
    return "Brief for this reply (never mention it):\n" + "\n".join(f"- {line}" for line in lines)


def _set_lines(settled: Settled, plan: Plan, state: Turnstate, registry: Registry) -> list[str]:
    technique = settled.decision.technique
    if state.running is not None and state.running.phase == FEELINGS:
        if settled.guarded:
            return []
        return ["The set's last stage is done and you asked how they feel now: answer how they feel, warmly, in a "
                "sentence or two, carrying their new way of seeing it forward. Recap nothing."]
    if technique is None:
        return []
    framework = registry.get(technique.framework_id)
    if framework is None:
        return []
    if technique.outcome is TechniqueOutcome.OFFERED and technique.phase == START_BUTTONS:
        return []
    if technique.outcome is TechniqueOutcome.OFFERED and technique.phase == OFFERING:
        if state.open_offer is not None:
            return ["Answer what they asked about the set in a sentence or two; its buttons show again."]
        goal = rec.goal(settled.record_after) or {}
        belief = plan.offer_check.belief.summary if plan.offer_check else ""
        return [f"The lead-in: tie the questions to what they want ({goal.get('summary', '')}); name the belief once, "
                f"as a possibility ({belief}); say a belief can feel true without being a fact, and how they could look "
                "at it. Don't name the set or its steps: the app shows its buttons."]
    if technique.phase == FEELINGS:
        return []
    stage = framework.stages.get(technique.phase) or {}
    asked = f"Its line, said once where it reads naturally: \"{line_of(framework, technique.phase)}\" Its purpose: " \
            f"{stage.get('purpose', '')}"
    if state.running is None:
        said = rec.said(settled.record_after)
        filled = [f"\"{line_of(framework, stage_id)}\" They said: "
                  + "; ".join(f"\"{said[i]['text']}\"" for i in cited if i < len(said))
                  for stage_id in stages_of(framework)
                  if (cited := rec.stages(settled.record_after).get(stage_id)) and stage_id != technique.phase]
        start = ["Start the set: first fill in each stage they have answered, in order, as its line and one short line "
                 "of what they said:", *filled] if filled else ["Start the set."]
        return [*start, f"Then the first stage they haven't answered. {asked}"]
    if technique.phase != state.running.phase:
        return [f"Move to the next stage. {asked}"]
    return [f"Stay on the current stage, whose line is already said. Its purpose: {stage.get('purpose', '')}"]
