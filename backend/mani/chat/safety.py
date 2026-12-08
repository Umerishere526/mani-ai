# ABOUTME: Where a conversation stands on safety (clear, unsure or danger), which the turn's rule (chat/worry.py) sets
# ABOUTME: from the model's judgment, and how urgent the help is in a message code answers without the model.

from __future__ import annotations

from enum import StrEnum


class State(StrEnum):
    CLEAR = "clear"
    UNSURE = "unsure"
    DANGER = "danger"


class Urgency(StrEnum):
    """What help a message code answers without the model names (the client's V2 safety protocol, Part Three 13 to
    16): none in an ordinary conversation, 988 in a safety conversation, 911 once an emergency is identified."""

    ORDINARY = "ordinary"
    SUPPORT = "support"
    EMERGENCY = "emergency"
