# ABOUTME: The writer's draft, the overseer's review and the composed reply: strict JSON schemas the providers accept.
# ABOUTME: Read from the schemas themselves, with no model call.

import json

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.reply import Draft, Review, TurnReply


def test_the_draft_the_review_and_the_reply_are_accepted_as_strict_json_schemas():
    assert set(to_strict_json_schema(Draft)["properties"]) == {"route", "text", "action", "framework", "stage", "notes",
                                                               "title", "options"}
    assert set(to_strict_json_schema(Review)["properties"]) == {"safety", "safety_text", "safety_line", "rejected",
                                                                "reading", "checks", "verdict", "note"}
    assert set(to_strict_json_schema(TurnReply)["properties"]) == {
        "route", "text", "action", "framework", "stage", "notes", "title", "options", "safety", "rejected",
        "safety_line", "reading"}


def test_the_route_comes_before_the_text():
    """The reading of the moment is settled before the words (2026-11-22)."""
    assert list(to_strict_json_schema(Draft)["properties"])[:2] == ["route", "text"]


def test_the_route_keeps_the_belief_and_what_they_came_for():
    """What stops a confirmed belief being asked for again and keeps past or ahead straight (2026-11-23)."""
    route = to_strict_json_schema(Draft)["$defs"]["Route"]["properties"]
    assert set(route) == {"core", "core_confirmed", "came_for", "came_for_when"}


def test_the_route_keeps_nothing_in_their_words():
    """What the picture held in their words, the reply handed back to them (2026-11-20)."""
    properties = to_strict_json_schema(Draft)["$defs"]["Route"]["properties"]
    assert not [name for name, field in properties.items() if "in their words" in field.get("description", "")]


def test_a_rejection_must_say_its_kind_a_misread_a_disagreed_point_or_a_redirection():
    """A fair challenge was kept as a rejected reading and never raised again (the boss conversation, 2026-11-22)."""
    rejected = to_strict_json_schema(Review)["$defs"]["Rejected"]
    assert "kind" in rejected["required"]
    assert set(rejected["properties"]["kind"]["enum"]) == {"misread", "disagreed_with_point", "redirected"}


def test_the_core_is_a_guess_from_their_words_and_the_notes_are_never_a_list_to_ask():
    """A code review, 2026-11-23: "null until they have said it" and notes kept as "Still need: …" made Mani ask again."""
    schema = Draft.model_json_schema()
    core = schema["$defs"]["Route"]["properties"]["core"]["description"]
    assert "plain from their words" in core and "want" not in core
    notes = schema["properties"]["notes"]["description"]
    assert "what they have already told you" in notes and "never a list of things to ask" in notes


def test_the_review_s_checks_are_one_word_readings():
    checks = to_strict_json_schema(Review)["$defs"]["Checks"]["properties"]
    assert {name: set(field["enum"]) for name, field in checks.items()} == {
        "progress": {"moving", "circling"}, "insight": {"not_due", "given", "due_missing", "forced"},
        "style": {"fits", "drifted"}, "move": {"approved", "refused"}, "faithful": {"kept", "rewrote"},
        "plain": {"plain", "unclear"}}


def test_the_writer_s_schema_says_nothing_about_safety():
    """The writers are told nothing about safety: the overseer owns it (the design of 2026-11-24)."""
    assert "safety" not in json.dumps(Draft.model_json_schema()).lower()


def test_the_review_requires_the_reading_and_the_checks_require_faithful_and_plain():
    schema = to_strict_json_schema(Review)
    assert "reading" in schema["required"]
    assert schema["properties"]["reading"] and list(schema["properties"]).index("reading") < list(
        schema["properties"]).index("checks")
    assert {"faithful", "plain"} <= set(schema["$defs"]["Checks"]["required"])
