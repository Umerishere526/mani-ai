# ABOUTME: The turn's reply as the model fills it: a strict JSON schema the providers accept.
# ABOUTME: Read from the schema itself, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.reply import TurnReply


def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"rejected", "route", "text", "action", "framework", "stage", "safety", "notes",
                                         "title"}


def test_rejected_readings_and_the_route_come_before_the_text():
    """What they rejected is settled before the picture and the words (2026-11-22)."""
    assert list(to_strict_json_schema(TurnReply)["properties"])[:3] == ["rejected", "route", "text"]


def test_the_route_can_link_two_things_they_said():
    """One earlier point and what it adds, never a summary (MIBot, JMIR Mental Health 2024)."""
    route = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]
    assert "link" in route
    assert set(to_strict_json_schema(TurnReply)["$defs"]["Link"]["properties"]) == {"latest", "earlier", "adds"}

def test_listening_early_is_its_own_next_step():
    """Early in Supportive and Reflective the step is listening, which may notice one small thing; a support reply
    after something painful gives no reading. Two different steps, so two values (the final review, 2026-11-19)."""
    route = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]["next"]
    assert "listen" in route["enum"] and "support" in route["enum"]


def test_the_route_records_whether_mani_has_related():
    """Relating is owed until it has happened (the therapist review, 2026-11-19): the reply keeps that in its route."""
    related = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]["related"]
    assert related["type"] == "boolean"


def test_the_route_holds_a_working_picture():
    """Before each reply MANI updates what it understands is going on underneath (2026-11-19)."""
    fields = list(to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"])
    assert fields[:5] == ["goal", "feeling", "underneath", "keeps_going", "helps"]


def test_the_route_has_no_story_summary():
    """A story rewritten before every reply came back in the reply as the person's words (2026-11-20)."""
    assert "happened" not in to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]


def test_the_route_can_stay():
    """Right after something painful the reply stays with it, as a step of its own (the client, 2026-11-20)."""
    assert "stay" in to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]["next"]["enum"]


def test_the_route_keeps_nothing_in_their_words():
    """What the picture held in their words, the reply handed back to them (2026-11-20)."""
    properties = to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"]
    assert not [name for name, field in properties.items() if "in their words" in field.get("description", "")]


def test_the_route_holds_what_they_need_and_what_doesnt_fit():
    """Understanding before helping, and noticing what contradicts their account (Lolly's test, 2026-11-20)."""
    fields = list(to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"])
    assert fields[fields.index("helps") + 1:fields.index("helps") + 3] == ["needs", "doesnt_fit"]


def test_a_rejected_reading_must_say_whether_it_was_misread_or_a_point_they_disagreed_with():
    """A fair challenge was kept as a rejected reading and never raised again (the boss conversation, 2026-11-22)."""
    rejected = to_strict_json_schema(TurnReply)["$defs"]["Rejected"]
    assert "kind" in rejected["required"]
    assert set(rejected["properties"]["kind"]["enum"]) == {"misread", "disagreed_with_point"}
