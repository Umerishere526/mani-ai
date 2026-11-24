# ABOUTME: The turn's reply as the model fills it: a strict JSON schema the providers accept.
# ABOUTME: Read from the schema itself, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.reply import TurnReply


def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"rejected", "route", "text", "action", "framework", "stage", "safety", "notes",
                                         "title", "options"}


def test_rejected_readings_and_the_route_come_before_the_text():
    """What they rejected is settled before the picture and the words (2026-11-22)."""
    assert list(to_strict_json_schema(TurnReply)["properties"])[:3] == ["rejected", "route", "text"]


def test_the_route_is_a_reading_of_the_moment():
    """What moment this is, the core underneath once seen, and what they want: nothing else (2026-11-23)."""
    route = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]
    assert set(route) == {"situation", "core", "core_confirmed", "wants", "came_for", "came_for_when", "on_now"}
    assert {"vent", "dont_know", "declined", "practical", "set", "after_set"} <= set(route["situation"]["enum"])


def test_the_route_has_no_story_summary():
    """A story rewritten before every reply came back in the reply as the person's words (2026-11-20)."""
    assert "happened" not in to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]


def test_the_route_keeps_nothing_in_their_words():
    """What the picture held in their words, the reply handed back to them (2026-11-20)."""
    properties = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]
    assert not [name for name, field in properties.items() if "in their words" in field.get("description", "")]


def test_a_rejection_must_say_its_kind_a_misread_a_disagreed_point_or_a_redirection():
    """A fair challenge was kept as a rejected reading and never raised again (the boss conversation, 2026-11-22)."""
    rejected = to_strict_json_schema(TurnReply)["$defs"]["Rejected"]
    assert "kind" in rejected["required"]
    assert set(rejected["properties"]["kind"]["enum"]) == {"misread", "disagreed_with_point", "redirected"}


def test_the_core_is_the_belief_or_fear_and_the_want_has_its_own_field():
    route = TurnReply.model_json_schema()["$defs"]["Route"]["properties"]
    assert "want" not in route["core"]["description"]
    assert "want to be different" in route["wants"]["description"]


def test_the_want_and_the_core_are_guesses_from_their_words_and_the_notes_are_never_a_list_to_ask():
    """A code review, 2026-11-23: "null until they have said it" and notes kept as "Still need: …" made Mani ask again."""
    schema = TurnReply.model_json_schema()
    route = schema["$defs"]["Route"]["properties"]
    assert "plain from their words" in route["wants"]["description"] and "until then" not in route["wants"]["description"]
    assert "plain from their words" in route["core"]["description"]
    notes = schema["properties"]["notes"]["description"]
    assert "what they have already told you" in notes and "never a list of things to ask" in notes
