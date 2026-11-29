# ABOUTME: Mani's fixed, client-authored lines: the greeting, the style question and the openers while a pause is owed.
# ABOUTME: Written here rather than generated, so they cost nothing; an offer's buttons are each style's labels.py.

from mani.chat.styles import STYLES

DEFAULT_NAME = "there"
# The greeting, the style they tapped, and that style's opener: a conversation's first three messages.
OPENING_MESSAGES = 3

# Wording from the client spec, docs/specs/conversational-styles.md "Conversation opening":
# every conversation starts by asking how the person wants to be spoken to.
STYLE_QUESTION = "How would you like me to speak with you today?"

# What Mani opens a new conversation with, in place of the style's opener, while a pause that has run out still owes
# the question how things are (muhammad, 2026-11-16). Fixed, so the opening costs no model call; the wording is ours
# until the client supplies hers.
RETURN_OPENER = (
    "Before we start, I want to check in with you. I paused our chat earlier because I was worried about what you "
    "were facing. How are things with that right now?"
)


def openers(return_check_owed: bool) -> dict[str, str]:
    """Each style's opener, or the question about the pause for every style while one is owed."""
    return {value: RETURN_OPENER if return_check_owed else style.opener for value, style in STYLES.items()}


def greeting(nickname: str | None, returning: bool) -> str:
    name = nickname or DEFAULT_NAME
    hello = f"Hi {name}, good to see you again." if returning else f"Hi {name}. It's MANI."
    return f"{hello} {STYLE_QUESTION}"

