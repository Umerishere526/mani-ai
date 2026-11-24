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
# After their answer to how they feel, while Mani asks whether they would like to think about one practical thing with
# Yes and No showing (muhammad, 2026-11-23). Only in the styles whose flow does not work a next step out first.
PRACTICAL = "practical_check"
# After the last stage: the set is done and a next step is worked out together, before how they feel and the closing
# buttons (muhammad, 2026-11-23).
NEXT_STEP = "next_step"


def stages_of(framework: Framework) -> list[str]:
    """The stages the person answers, in order: every phase after the offer."""
    return [phase for phase in framework.phases if phase != OFFERING]


def title_of(framework: Framework, stage: str) -> str:
    """A stage's name, such as "A: Activating Event", used only to explain the set before it starts."""
    return (framework.stages.get(stage) or {}).get("title", "")


def line_of(framework: Framework, stage: str) -> str:
    """What opens a stage when it is reached, such as "A is for Activating Event." (muhammad, 2026-11-23: the anchors
    are said again)."""
    return (framework.stages.get(stage) or {}).get("intro", "")


def first_stage_opening(framework: Framework) -> str:
    """How the reply that starts a set opens it: its first stage, with its line, never a stage filled in for them."""
    first = stages_of(framework)[0]
    return (f"its first stage, `{first}`: say its line, \"{line_of(framework, first)}\", then that stage's question. If "
            "the chat already holds what it needs, say that in one short line in your own words and ask only for what it "
            "does not hold yet. Never re-check what they already told you. Set stage to "
            f"`{first}`")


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
