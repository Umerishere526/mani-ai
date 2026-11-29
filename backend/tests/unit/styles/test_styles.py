# ABOUTME: Checks that each conversational style is its own folder with its own turn, offers, facts, questions, taps and write,
# ABOUTME: that no style's code reaches into another's, and that safety is not a style's own but shared (chat/safety/).

import ast
import importlib
import inspect
import pkgutil
import re
import sys

import pytest

from mani.chat.entry import dispatch
from mani.chat.styles import STYLES

OWN = ("turn", "apply", "updates", "offers", "facts", "questions", "taps", "fixed", "repairs", "fields", "framework", "context", "limits", "composer", "labels")
# Safety is one module every style shares: a fix made in one style's copy and missed in another would leave that style
# less safe.
SHARED = ("worry", "pause", "writes")


def test_each_style_turn_is_registered_and_is_that_styles_own_function():
    assert set(dispatch.STYLE_TURNS) == set(STYLES)
    for value, reply in dispatch.STYLE_TURNS.items():
        assert reply.__module__ == f"mani.chat.styles.{value}.turn", value


@pytest.mark.parametrize("value", sorted(STYLES))
def test_a_style_keeps_its_own_copy_of_every_rule_and_reads_no_other_style(value):
    others = [other for other in STYLES if other != value]
    found = {name for _, name, _ in pkgutil.iter_modules(importlib.import_module(f"mani.chat.styles.{value}").__path__)}
    assert set(OWN) <= found, f"{value} lacks {set(OWN) - found}"
    assert not set(SHARED) & found, f"{value} keeps its own copy of {set(SHARED) & found}"
    for name in found:
        module = importlib.import_module(f"mani.chat.styles.{value}.{name}")
        source = inspect.getsource(sys.modules[module.__name__])
        assert not any(f"styles.{other}" in source for other in others), f"{value}.{name} reaches into another style"
    turn = importlib.import_module(f"mani.chat.styles.{value}.turn")
    assert turn.apply.__module__ == f"mani.chat.styles.{value}.apply"



# What differs between styles on purpose, by module: an assignment to one of these names, and any comment or layout, is
# not compared. Everything else in a style's copy must match the others, so a fix made in one style and missed in
# another fails here.
DIFFERS_ON_PURPOSE = ("OFFER_FROM_MESSAGE", "QUESTION_RUN")
SAME_CODE = {"turn": STYLES, "apply": STYLES, "updates": STYLES, "offers": STYLES, "questions": STYLES,
             "taps": STYLES, "fixed": STYLES, "repairs": STYLES, "fields": STYLES, "facts": STYLES, "framework": STYLES,
             "context": STYLES, "limits": STYLES, "composer": STYLES, "labels": STYLES}


def _compared(node: ast.stmt) -> bool:
    """A style's imports of its own modules sort and wrap differently under each name, so they are not compared."""
    if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("mani.chat.styles.STYLE"):
        return False
    targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
    return not any(isinstance(target, ast.Name) and target.id in DIFFERS_ON_PURPOSE for target in targets)


def _shape(value: str, name: str) -> list[str]:
    """The module's code with the style's name swapped for a placeholder, parsed, so only the code itself is compared."""
    source = inspect.getsource(importlib.import_module(f"mani.chat.styles.{value}.{name}"))
    tree = ast.parse(re.sub(value, "STYLE", source, flags=re.IGNORECASE))
    return [ast.unparse(node) for node in tree.body if _compared(node)]


@pytest.mark.parametrize("name", sorted(SAME_CODE))
def test_the_styles_copies_of_a_module_differ_only_where_a_style_is_meant_to_differ(name):
    first, *rest = sorted(SAME_CODE[name])
    for other in rest:
        assert _shape(first, name) == _shape(other, name), (
            f"{first}/{name}.py and {other}/{name}.py have drifted apart: make the same change in every style, or, "
            "if the difference is meant, name what differs in DIFFERS_ON_PURPOSE")
