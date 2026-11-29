# ABOUTME: Loads the modules each conversational style keeps for itself (its offers, facts, questions, taps, fields) for the
# ABOUTME: style under test: MANI_TEST_STYLE, supportive by default. scripts/test_styles.sh runs the suite for each style.

import importlib
import os

STYLE = os.environ.get("MANI_TEST_STYLE", "supportive")


def load(name: str):
    """This style's own module, such as `offers`, `facts`, `questions`, `taps`, `repairs` or `fields`."""
    return importlib.import_module(f"mani.chat.styles.{STYLE}.{name}")
