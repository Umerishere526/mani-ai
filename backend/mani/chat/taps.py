# ABOUTME: What a message means when it is a tap on a button Mani showed (a style, a step of an offer, a closing choice)
# ABOUTME: or one of her offer labels typed whole. No button id comes on the wire, so a tap is a text match.

from __future__ import annotations

from dataclasses import dataclass

from mani.chat.greeting import (
    CONTINUE_CHATTING_LABEL, FEELINGS_LABELS, GO_TO_LIBRARY_LABEL, TELL_ME_MORE_LABEL, TRY_IT_LABEL,
)
from mani.chat.repairs import offer_buttons, start_buttons
from mani.chat.techniques import FIRST_STAGE_OPENING, STEPS, Registry, line_of, stages_of
from mani.llm.schema import SmartPrompt
from mani.models.rows import Framework, Message, MessageRole, SupportStyle, TechniqueState

TRY_IT = TRY_IT_LABEL.lower()
TELL_ME_MORE = TELL_ME_MORE_LABEL.lower()
CONTINUE_CHATTING = CONTINUE_CHATTING_LABEL.lower()
# The buttons Mani shows today, other than an offer's, whose tap the reply is told as a tap; an older message may carry
# a retired one. Her offer labels act only on an offer they can answer.
FEEL_BETTER = FEELINGS_LABELS[0].lower()
CURRENT_LABELS = frozenset(label.lower() for label in (*FEELINGS_LABELS, GO_TO_LIBRARY_LABEL))
# What may follow one of her labels typed whole: "try it." is her Try it.
END_PUNCTUATION = ".!?,;: "


@dataclass(frozen=True)
class TapEvent:
    """What a tap means for this turn: the fact the reply is told, and what code does because of it."""

    fact: str | None = None
    starting: Framework | None = None
    explain: Framework | None = None
    set_aside: bool = False
    # They tapped Feel better, or typed it whole.
    felt_better: bool = False


def find_tapped_prompt(history: list[Message], content: str, registry: Registry) -> SmartPrompt | None:
    """The button this message taps: one under Mani's most recent message that carried any, matched whole, else one of
    her offer labels typed whole (typed_label), whatever buttons that message carried."""
    typed = content.strip().lower()
    if not typed:
        return None
    for option in _last_offered(history):
        label = str(option.get("label", "")).strip().lower()
        if label and label == typed:
            return SmartPrompt.model_validate(option)
    return _her_button(content, registry)


def typed_label(content: str, registry: Registry) -> str | None:
    """Her offer label this message is, typed whole: Try it, Tell me more, Keep chatting or an active framework's Start,
    in any case and with spaces and end punctuation trimmed. A label inside a longer message is None."""
    button = _her_button(content, registry)
    return button.label if button is not None else None


def _her_button(content: str, registry: Registry) -> SmartPrompt | None:
    """Her offer button, as code sets it, whose label this whole message is."""
    buttons = [*offer_buttons(), *(button for fid in registry.ids for button in start_buttons(registry.get(fid)))]
    typed = content.strip().rstrip(END_PUNCTUATION).lower()
    return next((button for button in buttons if button.label.lower() == typed), None)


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


def tap_event(tapped: SmartPrompt | None, registry: Registry, offer: TechniqueState | None) -> TapEvent:
    """What the tap means for `offer`, the offer they can answer: one open, or one moved past that their label takes up
    again (decide.set_aside_offer). Try it and Start start only that offer's framework, Tell me more explains it unless
    her explanation is already showing, and Keep chatting sets it aside; with no such offer her offer labels mean
    nothing."""
    if tapped is None:
        return TapEvent()
    label = tapped.label.strip().lower()
    offered = registry.get(offer.framework_id) if offer is not None else None
    if tapped.technique or (offered is not None and label == TRY_IT):
        if offered is None or (tapped.technique and offered.id != tapped.technique):
            return TapEvent()
        first = stages_of(offered)[0]
        return TapEvent(starting=offered, fact=(
            f"They tapped to start {offered.name}. Your reply opens its first stage, `{first}`, with "
            f"{FIRST_STAGE_OPENING} (its line: \"{line_of(offered, first)}\"), even if the chat already touched it."
        ))
    if offered is not None and tapped.decline:
        return TapEvent(set_aside=True, fact=(
            f"They chose to keep talking instead of trying {offered.name}. The framework is skipped and the "
            "conversation moves on to practical possibilities: carry on with them toward those, and offer it again "
            "only if they ask for it."))
    if offered is not None and label == TELL_ME_MORE and offer.phase != STEPS:
        return TapEvent(explain=offered)
    if label == CONTINUE_CHATTING:
        return TapEvent(fact="They chose to continue chatting.")
    if label in CURRENT_LABELS:
        return TapEvent(fact=f'They tapped the button "{tapped.label}".', felt_better=label == FEEL_BETTER)
    return TapEvent()
