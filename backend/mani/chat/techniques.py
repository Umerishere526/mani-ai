# ABOUTME: The registry of active frameworks, keyed by id, and where each one's phases end.
# ABOUTME: Membership here is the closed set a model supplied technique id is checked against.

from __future__ import annotations

from mani.models.rows import Framework

# Every framework opens by offering itself. The schema enforces it; the machine relies
# on it to tell "nothing started" apart from "started at the beginning".
OFFERING = "offering"
# An offer whose five steps have been shown: the next answer starts the set, sets it aside, or is answered with the
# steps kept open once.
STEPS = "steps"
# How the reply that starts a set opens: Lolly's A uses what they already said, a moment or the pattern, and asks
# only what is missing (Master Threshold Appendix, Framework and progression).
FIRST_STAGE_OPENING = ("its line, then what they already told you for that stage in a sentence, and only the question "
                       "it still needs")


def stages_of(framework: Framework) -> list[str]:
    """The stages the person answers, in order: every phase after the offer."""
    return [phase for phase in framework.phases if phase != OFFERING]


def line_of(framework: Framework, stage: str) -> str:
    """What opens a stage when it is reached, such as "A is for Activating Event."."""
    return (framework.stages.get(stage) or {}).get("intro", "")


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

    @property
    def ids(self) -> list[str]:
        return list(self._by_id)

    @property
    def stages(self) -> tuple[str, ...]:
        """Every stage of the active frameworks, once each."""
        return tuple(dict.fromkeys(stage for f in self._by_id.values() for stage in stages_of(f)))

    def get(self, framework_id: str | None) -> Framework | None:
        return self._by_id.get(framework_id) if framework_id else None
