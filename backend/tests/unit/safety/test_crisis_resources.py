# ABOUTME: Checks the crisis resource list carries the reference US numbers the pause messages name, each with its
# ABOUTME: kind, the helpline directory for every country, and the words that pause the chat for each danger.

import re

from mani.chat.safety import crisis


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


def test_every_number_the_pause_words_name_is_a_listed_resource():
    listed = {number for r in crisis.RESOURCES for number in (r.phone, r.sms) if number}
    words = [crisis.pause_reply(about, 30) for about in ("someone_else", "from_someone", "body")]
    words += [crisis.intervention(no_one=no_one, acted=acted) for no_one in (True, False) for acted in (True, False)]
    for text in words:
        assert set(re.findall(r"\d{3,}", text)) <= listed, text


def test_the_crisis_words_are_the_clients_and_ask_nothing():
    """The Safety Threshold Appendix (2026-12-01): one approved text in every style, the Library after safety, and no
    question before the chat stops them answering."""
    words = crisis.intervention(no_one=False, acted=False)
    assert words.startswith("I'm concerned about your safety, and I want you to have the support you need right now. "
                            "Please contact someone you trust who can be with you and help you stay safe.")
    assert "If you feel you might act on these thoughts, please contact emergency services immediately." in words
    assert "I'm temporarily pausing our chat so you can connect with someone who can help you." in words
    assert words.endswith("It is available in our Library for additional emotional support.")
    assert "Calm Your Mind" in words and "?" not in words


def test_the_crisis_words_never_send_someone_alone_to_a_person_they_lack_or_say_might_act_after_they_acted():
    """R151: someone with no one gets the crisis line, never "someone you trust". R90: after an overdose, emergency
    services lead, never "if you feel you might act"."""
    alone = crisis.intervention(no_one=True, acted=False)
    assert "someone you trust" not in alone and "988" in alone
    acted = crisis.intervention(no_one=False, acted=True)
    assert "If you feel you might act" not in acted and "call 911" in acted


def test_the_pause_line_after_other_dangers_fits_whose_danger_it_is():
    """The live replays of 2026-11-13: one reply went out for chest pain, a bee sting, a stroke and a friend's overdose,
    saying "your safety" and offering suicide lines for a body emergency."""
    assert "everyone's safety" in crisis.pause_reply("someone_else", 30)
    assert "your safety" in crisis.pause_reply("from_someone", 30), "the danger is to them"
    assert "pausing our chat for 15 minutes." in crisis.pause_reply("from_someone", 900)
    body = crisis.pause_reply("body", 30)
    assert "your health" in body and "911" in body
    for about in ("someone_else", "from_someone", "body"):
        assert "988" not in crisis.pause_reply(about, 30), about
