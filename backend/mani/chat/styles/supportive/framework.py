# ABOUTME: How this style reads a framework's content: its stages, each stage's opening line, the five steps and the example.
# ABOUTME: Kept per style so a change to how one style shows a framework never moves another.

from __future__ import annotations

from mani.chat.framework.techniques import OFFERING
from mani.models.rows import Framework

# How the reply that starts a set opens, so the jump from the chat into the first stage is not abrupt.
FIRST_STAGE_OPENING = ("one short sentence that takes them from the whole story to one moment, then its line and that "
                       "stage's question")


def stages_of(framework: Framework) -> list[str]:
    """The stages the person answers, in order: every phase after the offer."""
    return [phase for phase in framework.phases if phase != OFFERING]


def line_of(framework: Framework, stage: str) -> str:
    """What opens a stage when it is reached, such as "A is for Activating Event."."""
    return (framework.stages.get(stage) or {}).get("intro", "")


def steps_text(framework: Framework, style: str) -> str:
    """The client's five steps for this style, with the ready question that closes them."""
    return ((framework.stages.get(OFFERING) or {}).get("explain") or {}).get(style) or framework.summary


def example_text(framework: Framework) -> str:
    """The worked example shown when they tap I need an example."""
    return (framework.stages.get(OFFERING) or {}).get("example") or framework.summary

