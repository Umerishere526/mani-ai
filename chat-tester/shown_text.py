# ABOUTME: Makes text somebody else wrote safe to hand to Streamlit, which renders every string as Markdown:
# ABOUTME: a person's words show exactly as typed, and Mani's keep their formatting but never load an image.

from __future__ import annotations

import re
from typing import Any

# Markdown lets any ASCII punctuation be escaped with a backslash, so escaping all of it leaves nothing to render:
# no image, no link, no formatting, no Streamlit colour or LaTeX.
_PUNCTUATION = re.compile(r"([!-/:-@\[-`{-~])")


def plain(text: str) -> str:
    """The text as typed, line breaks kept. For what a person wrote or the model noted about them: a title, a
    nickname, a message. An image in it would make the reader's browser call an address its writer chose."""
    return _PUNCTUATION.sub(r"\\\1", text).replace("\n", "  \n")


def without_images(text: str) -> str:
    """Mani's reply with its Markdown, except that an image shows as its text: a reply can be steered by what the
    person wrote. The bracket is escaped, not the mark before it, so a backslash already there cannot undo it."""
    return text.replace("![", "!\\[")


def shown(message: dict[str, Any]) -> str:
    """A chat message as the page shows it."""
    return without_images(message["content"]) if message["role"] == "mani" else plain(message["content"])
