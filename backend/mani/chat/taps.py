# ABOUTME: What a message means when it is a tap on a button Mani showed: a style, a step of an offer, or a closing
# ABOUTME: choice. A tap is a text match against the last reply's buttons, since no button id comes on the wire.

from __future__ import annotations

import re
from dataclasses import dataclass

from mani.chat.greeting import (
    CLOSING_KEEP_CHATTING_LABEL, EXAMPLE_LABEL, FINISH_LABEL, GIVE_ME_A_TOOL_LABEL, NO_LABEL, NOT_SURE_LABEL,
    SHOW_ME_HOW_LABEL, TALK_MORE_FIRST_LABEL, YES_LABEL,
)
from mani.chat.techniques import (
    PRACTICAL, Registry, example_text, first_stage_opening, stages_of, steps_text, title_of,
)
from mani.llm.schema import SmartPrompt
from mani.models.rows import Framework, Message, MessageRole, SupportStyle, TechniqueState

NOT_SURE = NOT_SURE_LABEL.lower()
SHOW_ME_HOW = SHOW_ME_HOW_LABEL.lower()
GIVE_ME_A_TOOL = GIVE_ME_A_TOOL_LABEL.lower()
EXAMPLE = EXAMPLE_LABEL.lower()
TALK_MORE_FIRST = TALK_MORE_FIRST_LABEL.lower()
FINISH = FINISH_LABEL.lower()
KEEP_CHATTING = CLOSING_KEEP_CHATTING_LABEL.lower()
YES = YES_LABEL.lower()
NO = NO_LABEL.lower()


@dataclass(frozen=True)
class TapEvent:
    """What a tap means for this turn: the fact the reply is told, and what code does because of it."""

    fact: str | None = None
    starting: Framework | None = None
    explain: Framework | None = None
    walk_through: Framework | None = None
    example: Framework | None = None
    set_aside: bool = False
    finishing: bool = False
    # Their answer to whether they would like to think about one practical thing: True for Yes, False for No.
    practical: bool | None = None


def find_tapped_prompt(history: list[Message], content: str) -> SmartPrompt | None:
    """The button this message taps, matched against the buttons under Mani's most recent message that carried any."""
    typed = content.strip().lower()
    if not typed:
        return None
    for option in _last_offered(history):
        label = str(option.get("label", "")).strip().lower()
        if label and label == typed:
            return SmartPrompt.model_validate(option)
    return None


def chosen_style(history: list[Message], content: str) -> SupportStyle | None:
    """The style this message picks, when it taps one of the greeting's style buttons. Read from the stored
    options, since `style` is a greeting-only key the model is never asked for."""
    typed = content.strip().lower()
    for option in _last_offered(history):
        if option.get("style") and str(option.get("label", "")).strip().lower() == typed:
            return SupportStyle(option["style"])
    return None


def _last_offered(history: list[Message]) -> list[dict]:
    """The buttons under Mani's most recent message, which may be none."""
    for message in reversed(history):
        if message.role is MessageRole.MANI:
            return message.prompt_options or []
    return []


def tap_event(tapped: SmartPrompt | None, registry: Registry, open_offer: TechniqueState | None, *,
              running: TechniqueState | None = None) -> TapEvent:
    """What the tap means. Start starts only the framework whose offer is still open, so a tap on an old button
    from a lapsed offer starts nothing. Yes and No mean something only under the practical question."""
    if tapped is None:
        return TapEvent()
    label = tapped.label.strip().lower()
    if running is not None and running.phase == PRACTICAL and label in (YES, NO):
        return _practical(label == YES)
    offered = registry.get(open_offer.framework_id) if open_offer is not None else None
    if tapped.technique:
        if offered is None or offered.id != tapped.technique:
            return TapEvent()
        return _start(offered)
    if offered is not None and tapped.decline:
        # A Keep chatting button stored before the client's sequence (2026-11-18) meant no for now.
        return TapEvent(set_aside=True, fact=(
            f"They chose to keep talking instead of trying {offered.name}. Carry on with them; you may offer it again "
            "later when it fits."))
    if offered is not None and label == NOT_SURE:
        return TapEvent(explain=offered)
    if offered is not None and label == SHOW_ME_HOW:
        steps = "; ".join(title_of(offered, stage) for stage in stages_of(offered))
        return TapEvent(walk_through=offered, fact=(
            f"They tapped Show me how for {offered.name}. Walk them through its steps with their own situation: one "
            "short line for each step, in order, saying what that step would be in their case, from what they told "
            f"you, never the step's name alone (its steps: {steps}). At most one sentence before them, then ask "
            "\"Are you ready to dive into a real life situation?\". Never add a detail they didn't give: a step the "
            "chat hasn't reached says what they would look at there. Don't question what they believe and don't start "
            "the set."))
    if offered is not None and label == GIVE_ME_A_TOOL:
        return _start(offered)
    if offered is not None and label == EXAMPLE:
        return TapEvent(example=offered)
    if offered is not None and label == TALK_MORE_FIRST:
        return TapEvent(set_aside=True, fact=(
            f"They chose to talk more before trying {offered.name}. Carry on with them; you may offer it again later "
            "when it fits."))
    if label == FINISH:
        return TapEvent(finishing=True,
                        fact="They tapped Finish for Now. Say goodbye warmly in a sentence or two, and ask nothing.")
    if label == KEEP_CHATTING:
        return TapEvent(fact="They chose to keep chatting after the set of questions.")
    return TapEvent(fact=f'They tapped the button "{tapped.label}".')


def _practical(wants: bool) -> TapEvent:
    """Their answer to whether they would like to think about one practical thing."""
    if wants:
        return TapEvent(practical=True, fact=(
            "They tapped Yes: they would like to think about one practical thing for what they are facing. Give one idea "
            "they could try in their situation, as a possibility they can take or change, drawn from what they told you, "
            "then ask how it fits. Never a list or a plan."))
    return TapEvent(practical=False, fact=(
        "They tapped No: they do not want a practical step now. In a sentence or two carry what they found forward, "
        "ask nothing, and set action to finish: the closing buttons follow."))


def _start(framework: Framework) -> TapEvent:
    """A tap that starts the open offer's set: Start, or Give me a tool."""
    return TapEvent(starting=framework,
                    fact=(f"They tapped to start {framework.name}. Begin at once: say nothing about the button, the tool or "
                          f"the set itself. Your reply opens it with {first_stage_opening(framework)}."))


def explain_fact(framework: Framework, style: str) -> str:
    """Not sure: what the reply is told, with the client's five steps for their style as its material (the client,
    2026-11-20: explained for this person, not the same text for everyone)."""
    return (f"They tapped Not sure about {framework.name}. In a few sentences, in your style, say what it is, how its "
            "steps work and how it might help with what they want, written for them, from this material (never word "
            f"for word): {steps_text(framework, style)} Don't start it, and ask nothing: its start buttons follow your "
            "reply.")


def example_fact(framework: Framework) -> str:
    """I need an example: what the reply is told. The example is a different situation of the same kind as theirs, in the
    shape of the client's own (the client, 2026-11-23: a boss and a sick child were shown to someone facing a holiday
    alone; the live chat then got an example with the person's own facts and words, which hands over the answers)."""
    return (f"They tapped I need an example for {framework.name}. Write a short worked example for someone in a "
            "a different situation of the same kind as theirs (another person, another setting): never their facts or their "
            "words, and never their own answers written for them. Say first that "
            "this is how it can go for someone in a situation like theirs, then one short line for each step, each "
            f"opening with its label: {_example_labels(framework)}. Don't start the set, and ask nothing: its start "
            "buttons follow your reply.")


def _example_labels(framework: Framework) -> str:
    """The lettered labels of the client's example ("A (what happened)"), without its own situation, which the model
    would copy."""
    return "; ".join(re.findall(r"^- ([A-Z] \([^)]*\))", example_text(framework), flags=re.MULTILINE))
