# ABOUTME: Holds the example replies and lead-ins in the prompt files to the rules the prompt gives Mani, since the model
# ABOUTME: copies an example before it follows a rule: no dash, no semicolon, American spelling, no stock line, one question.

import re

import pytest

from scripts.seed import PROMPTS_DIR

# An example is a quote that opens a line and ends one (paragraphs included), or one that follows a colon and ends its line.
EXAMPLE = re.compile(r'^"([^"]+)"$|: "([^"\n]+)"$', re.MULTILINE)
BRITISH = re.compile(
    r"\b(grey|colour|favour|organis|criticis|realis|behaviour|recognis|centre|apologis|going round)", re.IGNORECASE)
STOCK = ("that's understandable", "i can see why", "that makes sense", "i hear you", "that must be hard")
CHAT_FILES = sorted(p for p in PROMPTS_DIR.rglob("*.md") if p.name not in {"summarization.md", "judge.md"})


def examples():
    found_examples = []
    for path in CHAT_FILES:
        body = path.read_text().split("---", 2)[2]
        for found in EXAMPLE.finditer(body):
            text = found.group(1) or found.group(2)
            found_examples.append(pytest.param(text, id=f"{path.name}:{text[:30]}"))
    return found_examples


@pytest.mark.parametrize("example", examples())
def test_an_example_keeps_the_rules_it_teaches(example):
    assert not re.search(r"[—–;]| - ", example)
    assert not BRITISH.search(example)
    assert not any(line in example.lower() for line in STOCK)
    assert example.count("?") <= 1
