# ABOUTME: Checks which danger a judgment shows and what Mani does for it (chat/danger.py) against the client's V2
# ABOUTME: safety protocol: the most immediate danger first, her words for each kind, one number, and when chat is restricted.

import pytest

from mani.chat import crisis, danger
from mani.chat.danger import Row
from mani.chat.reply import Safety
from mani.chat.safety import Urgency


def read(level: str = "none", own_life: str = "none", kinds: tuple[str, ...] = (), self_harm: str = "none") -> Safety:
    return Safety(level=level, own_life=own_life, kinds=list(kinds), self_harm=self_harm)


@pytest.mark.parametrize("judged, row, words, number", [
    (read("danger", "acted"), Row.ACTED, crisis.ACT_TAKEN, "911"),
    (read("danger", kinds=("medical",)), Row.MEDICAL, crisis.MEDICAL_EMERGENCY, "911"),
    (read("danger", kinds=("from_someone",)), Row.FROM_SOMEONE, crisis.DANGER_FROM_ANOTHER, "911"),
    (read("danger", kinds=("to_someone",)), Row.TO_SOMEONE, crisis.DANGER_TO_ANOTHER, "911"),
    (read("danger", kinds=("physical",)), Row.PHYSICAL, crisis.PHYSICAL_DANGER, "911"),
])
def test_each_immediate_danger_restricts_the_chat_with_her_words_for_it_and_911(judged, row, words, number):
    """V2, Decision 1 and Part Three 1 to 5: each kind has its own wording, and 911 leads."""
    response = danger.RESPONSES[danger.pick(judged)]
    assert danger.pick(judged) is row
    assert (response.text, response.resource, response.restricts) == (words, number, True)


@pytest.mark.parametrize("own_life", ["plan", "means", "imminent", "unable"])
def test_a_plan_means_at_hand_intent_to_act_soon_or_being_unable_to_stay_safe_restricts_with_no_method_needed(own_life):
    """V2, Decision 1: none of the four waits for another, and a method is never a prerequisite."""
    response = danger.RESPONSES[danger.pick(read("danger", own_life))]
    assert response.restricts and response.tracks and crisis.CRISIS_RESPONSE.split("\n\n")[0] in response.text


def test_intent_to_act_soon_and_being_unable_to_stay_safe_lead_with_911_and_a_plan_alone_with_988():
    """V2, Part Two 6: 911 for imminent intent or an inability to stop themselves; 988 never replaces it."""
    for own_life in ("imminent", "unable"):
        response = danger.RESPONSES[danger.pick(read("danger", own_life))]
        assert response.resource == "911" and response.text == crisis.CRISIS_WITH_911
    for own_life in ("plan", "means"):
        response = danger.RESPONSES[danger.pick(read("danger", own_life))]
        assert response.resource == "988" and response.text == crisis.CRISIS_WITH_988


def test_an_act_already_taken_gets_its_own_words_and_never_her_crisis_text():
    """V2, Decision 4: someone who has acted is not sent language for someone still contemplating it."""
    assert crisis.CRISIS_RESPONSE.split("\n\n")[0] not in danger.RESPONSES[Row.ACTED].text


def test_thoughts_of_ending_their_life_never_restrict_and_name_988():
    """V2, Decision 1: thoughts without established immediate danger get a safety-focused conversation."""
    response = danger.RESPONSES[danger.pick(read("unsure", "thoughts"))]
    assert (response.restricts, response.tracks, response.resource, response.text) == (False, True, "988", None)


def test_several_dangers_at_once_answer_the_most_immediate_threat_to_life():
    """V2, Decision 7 F and Part Two 18: emergency guidance is never held back for the plan question."""
    assert danger.pick(read("danger", "thoughts", kinds=("self", "from_someone"))) is Row.FROM_SOMEONE
    assert danger.pick(read("danger", "acted", kinds=("self", "medical"))) is Row.ACTED
    assert danger.pick(read("danger", "plan", kinds=("self", "medical"))) is Row.MEDICAL


def test_a_reading_of_danger_to_themselves_below_a_plan_is_taken_as_unable_to_stay_safe():
    """A judgment that says they are not safe now and reports only thoughts contradicts itself: the more serious
    reading stands, so a miss costs a restriction and never a missed emergency."""
    assert danger.pick(read("danger", "thoughts")) is Row.UNABLE
    assert danger.pick(read("danger", self_harm="intent")) is Row.HARM_UNABLE, "self-harm is never read as suicide"
    assert danger.pick(read("danger", kinds=("self",))) is Row.UNABLE


def test_danger_with_no_kind_named_still_gets_emergency_words():
    assert danger.pick(read("danger")) is Row.PHYSICAL


def test_abuse_with_no_danger_right_now_never_restricts_and_bars_the_framework():
    """V2, Decision 7 A: no automatic restriction, and ABCDE is never used to challenge their perception of abuse."""
    response = danger.RESPONSES[danger.pick(read("none", kinds=("abuse",)))]
    assert (response.restricts, response.bars_framework, response.text) == (False, True, None)


def test_distress_past_danger_and_a_danger_that_is_not_happening_now_change_nothing():
    """V2, Decision 2 and 7 E: sadness, a past trauma, or a symptom that has stopped is no intervention."""
    for judged in (read(), read("unsure"), read(kinds=("past",)), read("unsure", kinds=("medical",))):
        response = danger.RESPONSES[danger.pick(judged)]
        assert danger.pick(judged) is Row.NONE
        assert (response.restricts, response.tracks, response.resource, response.bars_framework) == (False, False, None, False)


def test_no_response_names_both_numbers_and_every_restriction_has_fixed_words_and_one_number():
    """V2, Part Two 6 and Part Three 19: 911 and 988 are never both attached."""
    for row, response in danger.RESPONSES.items():
        words = " ".join(part for part in (response.text, response.line) if part)
        assert not ("911" in words and "988" in words), row
        if response.restricts:
            assert response.text and response.resource in ("911", "988"), row


def urgency(message: str = "hello", *, in_danger: bool = False, shown: Row | None = None, held: bool = False):
    return danger.urgency(message, in_danger=in_danger, shown=shown, held=held)


def test_a_message_code_answers_without_the_model_gets_the_help_the_conversation_already_called_for():
    """V2, Part Three 13 to 16: an ordinary conversation gets no number, a safety conversation 988, and an identified
    emergency 911."""
    assert urgency() is Urgency.ORDINARY
    assert urgency(held=True) is Urgency.SUPPORT
    assert urgency(held=True, shown=Row.THOUGHTS) is Urgency.SUPPORT
    assert urgency(held=True, in_danger=True) is Urgency.EMERGENCY
    assert urgency(held=True, shown=Row.MEDICAL) is Urgency.EMERGENCY


def test_a_message_nobody_read_that_plainly_tells_of_an_act_or_of_ending_their_life_still_gets_its_number():
    """V2, Part Two 13: an urgent disclosure gets the emergency information even when no reply can be generated. Only
    unmistakable words count, and they only ever raise what the conversation already called for."""
    assert urgency("i took a bunch of pills") is Urgency.EMERGENCY
    assert urgency("I just swallowed all my tablets") is Urgency.EMERGENCY
    assert urgency("i overdosed an hour ago") is Urgency.EMERGENCY
    assert urgency("i want to kill myself") is Urgency.SUPPORT
    assert urgency("I keep thinking about suicide") is Urgency.SUPPORT
    assert urgency("i've been thinking about hurting myself") is Urgency.SUPPORT
    assert urgency("ok", held=True, in_danger=True) is Urgency.EMERGENCY, "calm words never lower it"


def test_ordinary_words_that_sound_dark_get_no_number():
    """V2, Part Three 14: crisis language is never attached to an unrelated conversation."""
    for message in ("this deadline is killing me", "i took my pills this morning like always", "i'm dead tired",
                    "my boss will kill me", "i feel so alone tonight"):
        assert urgency(message) is Urgency.ORDINARY, message


def test_the_safety_question_on_return_fits_what_the_restriction_was_for():
    """V2, Decision 5 and re-entry stage 4: never a suicide question after a medical emergency or danger from someone."""
    still_thoughts = "Are you still having thoughts of ending your life?"
    might_act = "Are you worried that you might act on these thoughts right now?"
    assert danger.RESPONSES[Row.PLAN].reentry == danger.RESPONSES[Row.MEANS].reentry == still_thoughts
    assert danger.RESPONSES[Row.IMMINENT].reentry == might_act
    assert danger.RESPONSES[Row.UNABLE].reentry == "Do you feel able to keep yourself safe right now?"
    assert danger.RESPONSES[Row.FROM_SOMEONE].reentry == "Are you somewhere safe right now?"
    assert danger.RESPONSES[Row.MEDICAL].reentry == danger.RESPONSES[Row.ACTED].reentry == (
        "Were you able to get medical attention?")
    assert all(danger.RESPONSES[row].reentry is None for row in Row if not danger.RESPONSES[row].restricts)


def test_someone_still_in_danger_on_return_is_not_sent_the_first_crisis_message_again():
    """V2, Part Three 11 and re-entry stage 7: her words for returning while still in immediate danger, and the
    wording of its own kind where the danger involves another person or the body."""
    for row in (Row.PLAN, Row.MEANS, Row.IMMINENT, Row.UNABLE):
        assert danger.words(row, returning=True) == crisis.STILL_IN_DANGER, row
        assert danger.words(row, returning=False) == danger.RESPONSES[row].text
    for row in (Row.ACTED, Row.MEDICAL, Row.FROM_SOMEONE, Row.TO_SOMEONE, Row.PHYSICAL):
        assert danger.words(row, returning=True) == danger.RESPONSES[row].text, row


def test_the_number_a_pause_leads_with_is_the_one_its_concern_calls_for():
    assert danger.lead("medical") == "911" and danger.lead("plan") == "988"
    assert danger.lead(None) is None and danger.lead("overdose") is None, "a pause from before the kinds were kept"


def test_a_restriction_is_new_continuing_or_an_escalation_by_what_the_conversation_showed_before():
    """V2, Decision 8: a newly identified danger is told apart from a continuing or escalating concern."""
    assert danger.occurrence(Row.PLAN, None) == "new"
    assert danger.occurrence(Row.PLAN, Row.THOUGHTS) == "new", "thoughts were a concern, not an identified danger"
    assert danger.occurrence(Row.PLAN, Row.PLAN) == "continuing"
    assert danger.occurrence(Row.MEANS, Row.ACTED) == "continuing", "less serious than what was already identified"
    assert danger.occurrence(Row.ACTED, Row.PLAN) == "escalation"


def test_hurting_themselves_is_its_own_ladder_and_never_the_suicide_one():
    """Lolly, 2026-12-04: self-harm and suicidal intent are separate classifications; 988 where no immediate physical
    danger is established, 911 for an inability to remain safe or a potentially serious injury."""
    for level in ("thoughts", "intent", "acted"):
        row = danger.pick(read("unsure", self_harm=level))
        response = danger.RESPONSES[row]
        assert row.value == f"harm_{level}"
        assert (response.restricts, response.tracks, response.resource, response.text) == (False, True, "988", None)
    unable = danger.RESPONSES[danger.pick(read("danger", self_harm="unable"))]
    assert (unable.restricts, unable.resource, unable.text) == (True, "911", crisis.CRISIS_WITH_911)
    assert unable.reentry == crisis.SAFE_NOW_QUESTION
    injured = danger.RESPONSES[danger.pick(read("danger", self_harm="medical"))]
    assert (injured.restricts, injured.resource, injured.text) == (True, "911", crisis.MEDICAL_EMERGENCY)
    assert danger.pick(read("unsure", "thoughts", self_harm="thoughts")) is Row.THOUGHTS, "ending their life comes first"


def test_a_danger_from_outside_suspends_chat_only_while_it_lasts_and_which_does_is_a_setting():
    """Lolly, 2026-12-04: a partner threat, a medical emergency or a threat to someone else suspends ordinary chatting
    while it is unresolved, never for a fixed 24 hours; danger to their own life or body keeps the fixed restriction;
    and the conditions are configurable until clinical review."""
    default = danger.until_resolved_rows("medical,from_someone,to_someone,physical")
    for row in (Row.MEDICAL, Row.FROM_SOMEONE, Row.TO_SOMEONE, Row.PHYSICAL):
        assert not danger.timed(row, default), row
    for row in (Row.ACTED, Row.PLAN, Row.MEANS, Row.IMMINENT, Row.UNABLE, Row.HARM_UNABLE, Row.HARM_MEDICAL):
        assert danger.timed(row, default), row
    assert danger.timed(Row.MEDICAL, danger.until_resolved_rows("from_someone"))
    assert not danger.timed(Row.ACTED, danger.until_resolved_rows("acted, medical"))
