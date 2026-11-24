# ABOUTME: What belongs to one conversation style alone: its prompt file. A change to one style's file reaches no other
# ABOUTME: style (muhammad, 2026-11-23).

from __future__ import annotations


def prompt_name(style: str) -> str:
    """The prompt row, and the file in content/prompts, that holds this style's whole prompt."""
    return f"mani-{style}"
