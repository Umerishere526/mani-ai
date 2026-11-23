# ABOUTME: The registry of active frameworks, keyed by id, and where each one's phases end.
# ABOUTME: Membership here is the closed set a model supplied technique id is checked against.

from __future__ import annotations

from mani.models.rows import Framework

# Every framework opens by offering itself. The schema enforces it; the machine relies
# on it to tell "nothing started" apart from "started at the beginning".
OFFERING = "offering"
# An offer whose start buttons are showing, after Not sure or Show me how: the next answer starts the set, sets it
# aside, or lets it lapse.
STEPS = "steps"
# After the next step, while Mani asks how they feel now with the client's three buttons; the answer closes the set.
FEELINGS = "feelings_check"
# After the last stage: the set is done and a next step is worked out together, before how they feel and the closing
# buttons (muhammad, 2026-11-23).
NEXT_STEP = "next_step"


def stages_of(framework: Framework) -> list[str]:
    """The stages the person answers, in order: every phase after the offer."""
    return [phase for phase in framework.phases if phase != OFFERING]


def skippable(framework: Framework, stage: str) -> bool:
    """Whether a reply may pass this stage when the chat already holds it in their own words. The stages that do the
    work of the set are never passed."""
    return bool((framework.stages.get(stage) or {}).get("skippable"))


def title_of(framework: Framework, stage: str) -> str:
    """A stage's name, such as "A: Activating Event", used only to explain the set before it starts."""
    return (framework.stages.get(stage) or {}).get("title", "")


def ahead(framework: Framework, current: str | None) -> tuple[list[str], str | None]:
    """From the stage after `current` (or the first, at the start): the stages a reply may pass, in order, and the first
    one it may never pass, which is where it stops."""
    stages = stages_of(framework)
    start = stages.index(current) + 1 if current in stages else 0
    passable = []
    for stage in stages[start:]:
        if not skippable(framework, stage):
            return passable, stage
        passable.append(stage)
    return passable, None


def moving_on(framework: Framework, current: str | None) -> str:
    """Which stages the reply may pass and where it must stop, as the model is told it."""
    passable, stop = ahead(framework, current)
    parts = []
    if passable:
        parts.append(f"{', '.join(f'`{s}`' for s in passable)} may be passed when the chat already holds them in their "
                     "own words, each with one short line in your own words and never a question")
    if stop:
        parts.append(f"`{stop}` is never passed")
    return "; ".join(parts)


def first_stage_opening(framework: Framework) -> str:
    """How the reply that starts a set opens it: at the first stage the chat does not already hold, never a stage
    filled in from Mani's own guesses (a code review, 2026-11-23: opening every set at its first stage made them
    retell what they had said)."""
    return ("at the first stage the chat does not already hold in their own words: "
            f"{moving_on(framework, None)}. Ask only about the stage you open at, and set stage to it. Never re-check "
            "what they already told you. Never say a stage's name, letter or number")


def steps_text(framework: Framework, style: str) -> str:
    """The client's five steps for this style, with the ready question that closes them."""
    return ((framework.stages.get(OFFERING) or {}).get("explain") or {}).get(style) or framework.summary


def example_text(framework: Framework) -> str:
    """The worked example shown when they tap I need an example."""
    return (framework.stages.get(OFFERING) or {}).get("example") or framework.summary


class Registry:
    """The active frameworks, keyed by id.

    Loaded from admin.frameworks rather than hardcoded, so adding a framework is a
    content change. Membership of this registry is the closed set that model-supplied
    technique ids are checked against.
    """

    def __init__(self, frameworks: list[Framework]) -> None:
        self._by_id = {f.id: f for f in frameworks}

    def __contains__(self, framework_id: object) -> bool:
        return framework_id in self._by_id

    def __len__(self) -> int:
        return len(self._by_id)

    @property
    def ids(self) -> list[str]:
        return list(self._by_id)

    def get(self, framework_id: str | None) -> Framework | None:
        return self._by_id.get(framework_id) if framework_id else None
