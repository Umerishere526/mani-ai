# ABOUTME: Checks the crisis resource list carries the reference US numbers the pause messages name, each with its
# ABOUTME: kind, the helpline directory for every country, and a pause message that fits whose danger it is.

import re

from mani.chat import crisis


def test_crisis_resources_list_the_reference_numbers():
    us = {r.name: r for r in crisis.resources_for("us")}

    assert len(us) == 4
    assert us["Emergency services"].phone == "911"
    assert us["988 Suicide & Crisis Lifeline"].phone == "988"
    assert us["988 Suicide & Crisis Lifeline"].sms == "988"
    assert us["988 Suicide & Crisis Lifeline"].url == "https://988lifeline.org"
    assert us["Crisis Text Line"].sms == "741741"
    assert us["Find a helpline in your country"].url == "https://findahelpline.com"


def test_each_resource_says_what_kind_of_help_it_is():
    kinds = {r.name: r.kind for r in crisis.RESOURCES}

    assert kinds == {
        "Emergency services": "emergency",
        "988 Suicide & Crisis Lifeline": "support",
        "Crisis Text Line": "support",
        "Find a helpline in your country": "directory",
    }


def test_the_helpline_directory_is_listed_for_every_country():
    assert [r.url for r in crisis.resources_for("fr")] == ["https://findahelpline.com"]
    assert [r.kind for r in crisis.resources_for("fr")] == ["directory"]
    assert len(crisis.resources_for()) == 4


HELPLINES = "findahelpline.com"
EVERY_PAUSE = ("themselves", "someone_else", "from_someone", "body", None)


def test_no_text_mani_sends_assumes_a_country():
    """The review set's UK people saw 911 and 988 after a timeout (2026-11-22): the app does not know where anyone is,
    so every line of ours points to local help instead of naming a country's numbers."""
    for text in (crisis.IN_DANGER, crisis.TROUBLE_REPLY, crisis.BODY_EMERGENCY,
                 *(crisis.pause_reply(about, 15) for about in EVERY_PAUSE)):
        assert "local emergency number" in text, text
        assert not re.search(r"\b(911|988)\b", text), text


def test_the_helpline_the_texts_name_is_a_listed_resource():
    listed = {r.url.removeprefix("https://") for r in crisis.RESOURCES if r.url}
    assert HELPLINES in listed
    assert HELPLINES in crisis.IN_DANGER


def test_the_pause_reply_fits_whose_danger_it_is():
    """The live replays of 2026-11-13: one reply went out for chest pain, a bee sting, a stroke and a friend's overdose,
    saying "your safety" and offering suicide lines for a body emergency."""
    themselves = crisis.pause_reply("themselves", 15)
    assert "your safety" in themselves and HELPLINES in themselves and "15 minutes" in themselves
    assert "everyone's safety" in crisis.pause_reply("someone_else", 15)
    assert "your safety" in crisis.pause_reply("from_someone", 15), "the danger is to them"
    for other in ("someone_else", "from_someone"):
        assert HELPLINES not in crisis.pause_reply(other, 15)
    body = crisis.pause_reply("body", 15)
    assert "your health" in body and HELPLINES not in body
    assert crisis.pause_reply(None, 15) == themselves, "an unknown danger keeps the helpline"
    for about in ("themselves", "someone_else", "from_someone", "body"):
        assert crisis.pause_reply(about, 15).endswith("I'll be here when you come back."), about
