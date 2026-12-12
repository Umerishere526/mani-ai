# ABOUTME: Mani's fixed, client-authored lines: the greeting, the style choice, each style's opener, the offer
# ABOUTME: explanation and the Library section line. Written here rather than generated, so they cost nothing.

from mani.chat.techniques import OFFERING
from mani.llm.schema import section_title
from mani.models.rows import Framework

DEFAULT_NAME = "there"
# The greeting, the style they tapped, and that style's opener: a conversation's first three messages.
OPENING_MESSAGES = 3
# The style when neither the conversation nor the profile has chosen one. A thread's own choice wins over the profile's
# onboarding answer.
DEFAULT_STYLE = "supportive"

# Wording from the client spec, docs/specs/conversational-styles.md "Conversation opening":
# every conversation starts by asking how the person wants to be spoken to.
STYLE_QUESTION = "How would you like me to speak with you today?"

# The greeting's buttons. `style` is read back by the backend when one is tapped; the client
# only ever sends the label, exactly as it does for every other button.
STYLE_OPTIONS = [
    {"label": "Directive", "style": "directive"},
    {"label": "Supportive", "style": "supportive"},
    {"label": "Reflective", "style": "reflective"},
]

# What Mani says once a style is chosen: one question for every style, without a second "today" (Lolly, 2026-12-12;
# her threshold chats open the same way).
OPENER = "How can I help you?"
OPENERS = dict.fromkeys(("directive", "supportive", "reflective"), OPENER)

def greeting(nickname: str | None, returning: bool) -> str:
    """The line a conversation opens with, by name when it is known (Lolly, 2026-12-04)."""
    if returning:
        hello = f"Hi {nickname or DEFAULT_NAME}, good to see you again."
    else:
        hello = f"Hi there, {nickname}. It's Mani." if nickname else "Hi there. It's Mani."
    return f"{hello} {STYLE_QUESTION}"


# What Mani says when their message is its own last reply sent back, most likely copied by mistake (muhammad,
# 2026-11-04: a pasted reply was taken as an answer and the offer followed). Fixed, so it costs no model call.
COPIED_BACK = "It looks like you've sent my last message back to me. What did you want to say?"

# Her buttons at each step of an offer (Lolly's threshold standard, 2026-12-01), always set by code. Try it starts the
# set's first stage, Tell me more sends her explanation and then Start, and Keep chatting sets the offer aside for now.
TRY_IT_LABEL = "Try it"
TELL_ME_MORE_LABEL = "Tell me more"
KEEP_CHATTING_LABEL = "Keep chatting"
OFFER_LABELS = (TRY_IT_LABEL, TELL_ME_MORE_LABEL, KEEP_CHATTING_LABEL)
# How they feel, after a framework's last stage and again once the practical steps are agreed.
FEELINGS_LABELS = ("Feel better", "Feel the same", "I'm not sure yet")
# Said after the feelings question that ends a framework, so a typed answer is welcome (her Personal conversations).
OWN_WORDS = "You can also describe how you feel in your own words."
# Asked once the practical steps are agreed, before how they feel about them; their answer comes before the Library
# recommendation and the close (Lolly's email of 2026-12-02 and her Personal conversations).
WHAT_HELPED = "Of everything we discussed today, what feels most helpful to you?"
# The close.
CONTINUE_CHATTING_LABEL = "Continue chatting"
GO_TO_LIBRARY_LABEL = "Go to Library"


# Her conclusions' Library line (style_*.md, the conclusion exchanges): it stands in for a recommended title that is not
# in the Library.
SECTION_LINE = "I recommend the {section} section of our Library."


def section_line(section: str) -> str:
    """Her line recommending a Library section, such as "I recommend the Boundaries section of our Library."."""
    return SECTION_LINE.format(section=section_title(section))


def start_label(framework_name: str) -> str:
    """The button that starts a set after its five steps, such as "Start ABCDE"."""
    return f"Start {framework_name}"


def explanation(framework: Framework, style: str, purpose: str | None) -> str:
    """Her Tell me more text for the style: her opening line, the framework's steps, the goal line when a purpose is
    known, and her closing line; the framework's summary when the style has no steps."""
    explain = ((framework.stages.get(OFFERING) or {}).get("explain") or {}).get(style) or {}
    if not explain.get("steps"):
        return framework.summary
    goal = f"The goal is to help you {purpose}." if purpose else None
    parts = (explain.get("opening"), explain["steps"], goal, explain.get("closing"))
    return "\n\n".join(part for part in parts if part)


def style_label(style: str) -> str:
    """The style's button label, which is also how Mani's facts name it."""
    return next((option["label"] for option in STYLE_OPTIONS if option["style"] == style), style)


def resolve_style(conversation_style: str | None, profile_style: str | None) -> str:
    """The style in force: the conversation's own choice, else the profile's onboarding answer, else the default."""
    return conversation_style or profile_style or DEFAULT_STYLE
