# ABOUTME: A turn's manifest says which prompt rows really reached the model, read from the messages sent: in the system
# ABOUTME: prompt, in the facts, or absent, and flags a row every turn needs that is not in the system prompt.

import time
import uuid

from mani.chat import manifest
from mani.models.rows import Prompt
from mani.prompts.cache import Config


def config() -> Config:
    rows = {name: Prompt(id=uuid.uuid4(), name=name, content=f"{name} text", version=n)
            for n, name in enumerate(("mani", "mani_supportive", "mani_set", "mani_offer"), 1)}
    return Config(prompts=rows, registry=None, loaded_at=time.monotonic())


MESSAGES = [{"role": "system", "content": "mani text\n\nmani_supportive text\n\nthe guide"},
            {"role": "user", "content": "hello"}, {"role": "assistant", "content": "hi"},
            {"role": "user", "content": "again"}, {"role": "system", "content": "facts\n\nmani_set text"}]


def test_each_row_is_read_back_from_what_was_sent_and_the_sizes_are_counted():
    got = manifest.sent_to_model(config(), MESSAGES, ("mani", "mani_supportive", "mani_set", "mani_offer", "mani_judge"))
    assert got["blocks"] == {
        "mani": {"v": 1, "in": "system"}, "mani_supportive": {"v": 2, "in": "system"},
        "mani_set": {"v": 3, "in": "facts"}, "mani_offer": {"v": 4, "in": "absent"}, "mani_judge": {"in": "absent"}}
    assert got["chars"] == {"system": len(MESSAGES[0]["content"]), "conversation": len("hello") + len("hi") + len("again"),
                            "facts": len(MESSAGES[-1]["content"])}


def test_a_row_every_turn_needs_that_is_not_in_the_system_prompt_is_named():
    got = manifest.sent_to_model(config(), MESSAGES, ("mani", "mani_supportive"))
    assert manifest.missing(got, ("mani", "mani_supportive")) == []
    cut = [{**MESSAGES[0], "content": "mani text only"}, *MESSAGES[1:]]
    assert manifest.missing(manifest.sent_to_model(config(), cut, ("mani", "mani_supportive")), ("mani", "mani_supportive")) == [
        "mani_supportive"]
