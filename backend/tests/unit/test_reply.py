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
