# ABOUTME: Where a conversation stands on safety: clear, unsure or danger. The turn's rule (chat/worry.py) sets it from
# ABOUTME: the model's judgment of each message; code owns it.

from __future__ import annotations

from enum import StrEnum


class State(StrEnum):
    CLEAR = "clear"
    UNSURE = "unsure"
    DANGER = "danger"
