# ABOUTME: The planner's plan and the writer's reply as the models fill them: strict JSON schemas the providers accept.
# ABOUTME: Read from the schemas themselves, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.plan import Plan, Writing


def test_the_plan_is_accepted_as_a_strict_json_schema():
    assert list(to_strict_json_schema(Plan)["properties"]) == [
        "safety", "pushback", "said", "confirmed", "goal", "guesses", "open_threads", "landed", "latest_reasoning",
        "challenge", "step", "adds", "question", "set", "offer_check", "title"]


def test_stay_and_safety_are_steps():
    steps = set(to_strict_json_schema(Plan)["properties"]["step"]["enum"])
    assert {"stay", "safety", "stage", "relate"} <= steps


def test_pushback_has_three_kinds_and_cites_their_words():
    pushback = to_strict_json_schema(Plan)["$defs"]["Pushback"]
    assert set(pushback["properties"]["kind"]["enum"]) == {"misread", "disagreed_with_point", "already_said"}
    assert "said" in pushback["required"]


def test_a_said_entry_names_its_message():
    assert set(to_strict_json_schema(Plan)["$defs"]["Said"]["required"]) >= {"message", "text", "restates"}


def test_the_offer_check_holds_no_goal_of_its_own():
    """One goal, the plan's, so the record and the offer check cannot disagree (muhammad, 2026-11-22)."""
    assert set(to_strict_json_schema(Plan)["$defs"]["OfferCheck"]["properties"]) == {"heard", "belief"}


def test_the_writer_returns_only_text():
    assert list(to_strict_json_schema(Writing)["properties"]) == ["text"]
