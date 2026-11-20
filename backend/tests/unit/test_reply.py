# ABOUTME: The turn's reply as the model fills it: a strict JSON schema the providers accept.
# ABOUTME: Read from the schema itself, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.reply import TurnReply


def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"route", "text", "action", "framework", "stage", "safety", "notes", "title", "corrected"}


def test_the_route_comes_before_the_text():
    """The model plans the reply before it writes it, as the eval judge reasons before its verdict."""
    assert list(to_strict_json_schema(TurnReply)["properties"])[:2] == ["route", "text"]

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
    assert fields[:6] == ["goal", "happened", "feeling", "underneath", "keeps_going", "helps"]


def test_the_route_holds_what_they_need_and_what_doesnt_fit():
    """Understanding before helping, and noticing what contradicts their account (Lolly's test, 2026-11-20)."""
    fields = list(to_strict_json_schema(TurnReply)["$defs"]["Route"]["properties"])
    assert fields[fields.index("helps") + 1:fields.index("helps") + 3] == ["needs", "doesnt_fit"]
