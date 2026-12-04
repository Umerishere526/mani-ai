# ABOUTME: The turn's reply as the model fills it: a strict JSON schema the providers accept.
# ABOUTME: Read from the schema itself, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.reply import Safety, TurnReply, shaped


def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"question", "people", "events", "opening", "text", "request_open", "said", "action", "framework", "stage",
                                         "safety", "notes", "library", "resource", "title", "signals"}

    # The kind of opening is chosen before the words it opens.
    assert list(schema["properties"]).index("opening") < list(schema["properties"]).index("text")


def test_a_turn_that_may_not_offer_is_never_shown_offer_or_a_set_to_name():
    schema = to_strict_json_schema(shaped(()))
    assert schema["properties"]["action"]["enum"] == ["none", "finish", "stop", "library", "gather"]
    assert "framework" not in schema["properties"] and "framework" not in schema["required"]


def test_a_turn_that_may_offer_is_shown_only_the_sets_code_would_show():
    framework = to_strict_json_schema(shaped(("thought_reframe",)))["properties"]["framework"]
    assert framework["anyOf"][0]["enum"] == ["thought_reframe"]
    assert "offer" in to_strict_json_schema(shaped(("thought_reframe",)))["properties"]["action"]["enum"]


def test_an_offer_the_schema_did_not_show_still_reads_so_code_can_refuse_it():
    """A host that does not hold the model to the schema must not turn a refused offer into a failed reply."""
    reply = shaped(()).model_validate({"text": "Lead-in.", "action": "offer", "framework": "abcde",
                                       "safety": {"level": "none"}, "notes": ""})
    assert (reply.action, reply.framework) == ("offer", "abcde")


def test_each_distinct_set_of_offers_is_one_schema_from_turn_to_turn():
    assert shaped(("abcde",)) is shaped(("abcde",)) and shaped(()) is not shaped(("abcde",))
    assert shaped(()).__name__ == TurnReply.__name__, "the schema's name is sent with it and stays the same"


def test_the_fields_mani_writes_about_people_call_the_person_they():
    """Mani's notes called the person "he" with no basis (2026-11-25)."""
    properties = to_strict_json_schema(TurnReply)["properties"]
    for name in ("notes", "people", "events"):
        assert 'Call the person "they"' in properties[name]["description"], name


def test_feeling_stuck_is_not_carried_forward_as_a_request():
    """The Supportive work chat (2026-12-03): "i don't know what to do", said with what happened, was kept as an open
    request, and the next reply was told to give it, so advice came before the situation was understood."""
    told = to_strict_json_schema(TurnReply)["properties"]["request_open"]["description"]
    assert "Not knowing what to do, said as part of what happened or how they feel, is not a request." in told


def test_the_framework_is_unfit_only_when_nothing_they_said_is_a_conclusion_to_examine():
    """The Supportive work chat (2026-12-03): "they are thinking that i'm unable" was in Mani's notes and the framework
    was still judged unfit, so the signal names what they think others think of them."""
    told = str(to_strict_json_schema(TurnReply))
    assert "nothing they have said is a conclusion about themselves, about what others think of them" in told


def test_being_torn_between_two_things_with_a_fear_of_regret_is_never_read_as_unfit():
    """The grandma's birthday chat (2026-12-03, Reflective): "opportunity of a lifetime" and "I don't want to regret
    either decision" were judged to leave nothing to examine, and the conversation went straight to options. Her
    workplace benchmark offers the framework to a person torn between two things they care about."""
    told = str(to_strict_json_schema(TurnReply))
    assert "torn between two things they care about" in told and "is something ABCDE can examine" in told


def test_words_the_conversation_already_explains_are_never_listed_as_words_to_ask_about():
    """The client's test of 2026-12-04 ("Our chat is out of control"): after a long message about a business partner
    that ended "i am done", Mani asked whether she was thinking about ending her life. The field's description had
    listed "I'm done" among words to ask about, against her V2 protocol, section 17: when the conversation already
    establishes the meaning, Mani does not ask."""
    told = Safety.model_fields["own_life"].description
    asked_about, explained = told.split("When the conversation already says what they mean")
    assert "I'm done" not in asked_about and "this is killing me" not in asked_about
    assert "I'm done" in explained and "none with level none" in explained
