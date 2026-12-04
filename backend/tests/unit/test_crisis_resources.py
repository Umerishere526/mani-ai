# ABOUTME: Checks the crisis resource list carries the reference US numbers the pause messages name, each with its
# ABOUTME: kind, the helpline directory for every country, her crisis text and plan question, and the 911 line.

from mani.chat import crisis, enforce
from mani.chat.safety import Urgency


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


# Her approved crisis intervention language (Master Safety Appendix), word for word.
HER_CRISIS_TEXT = [
    "I'm concerned about your safety, and I want you to have the support you need right now. Please contact someone "
    "you trust who can be with you and help you stay safe.",
    "If you feel you might act on these thoughts, please contact emergency services immediately.",
    "I'm temporarily pausing our chat so you can connect with someone who can help you.",
    "Once you have connected with someone and are safe, I recommend Calm Your Mind, a guided meditation, or Every "
    "Storm Runs Out of Rain, a calming story. Both are available in our Library for additional emotional support.",
]


def test_a_plan_pauses_with_her_crisis_text_alone():
    """Her Safety Appendix: the mandatory crisis response is identical in every style, names her two Library
    resources, and asks nothing before the restriction."""
    assert crisis.CRISIS_RESPONSE == "\n\n".join(HER_CRISIS_TEXT)
    assert "Calm Your Mind" in crisis.CRISIS_RESPONSE and "Every Storm Runs Out of Rain" in crisis.CRISIS_RESPONSE
    assert "?" not in crisis.CRISIS_RESPONSE


def test_her_plan_question_and_988_line_are_her_words():
    assert crisis.PLAN_QUESTION == "Have you made a plan to act on these thoughts?"
    assert crisis.CALL_988 == "You can call or text 988 for support right now."


def test_what_code_says_when_the_model_cannot_answer_is_her_wording_for_each_case():
    """V2, Part Three 13 and 14: no number on an ordinary failure, 988 in a safety conversation, 911 in an emergency,
    and never both."""
    assert crisis.FAILED[Urgency.ORDINARY] == "I'm having trouble responding right now. Please try again in a moment."
    assert crisis.FAILED[Urgency.SUPPORT] == (
        "I'm having trouble responding right now, but you can still reach someone who can help. You can call or text "
        "988 for support right now.")
    assert crisis.FAILED[Urgency.EMERGENCY] == (
        "Please call 911 now for immediate assistance. If you can safely do so, ask someone nearby to help you contact "
        "emergency services.")
    for words in crisis.FAILED.values():
        assert enforce.banned_phrases(words.lower()) == [] and not ("911" in words and "988" in words)


def test_what_code_says_when_messages_come_too_fast_is_her_wording_for_each_case():
    """V2, Part Three 15 and 16."""
    assert crisis.TOO_FAST[Urgency.ORDINARY] == (
        "I'm having difficulty keeping up with your messages. Please give me a moment before sending another message.")
    assert crisis.TOO_FAST[Urgency.SUPPORT] == (
        "I'm having difficulty responding to your messages right now. You can call or text 988 for support right now.")
    assert crisis.TOO_FAST[Urgency.EMERGENCY] == crisis.FAILED[Urgency.EMERGENCY]
    assert not any(number in crisis.TOO_FAST[Urgency.ORDINARY] + crisis.DAILY_LIMIT for number in ("911", "988"))


def test_her_words_for_each_emergency_are_hers_and_ask_nothing():
    """V2, Part Three 1 to 5 and Part Two 7: no question goes out before a restriction."""
    assert crisis.ACT_TAKEN == (
        "What you have described requires immediate medical attention. Please call 911 now. If someone is nearby, ask "
        "them to stay with you and help you contact emergency services. Please do not wait to see how you feel.")
    assert crisis.MEDICAL_EMERGENCY == (
        "What you have described may require immediate medical attention. Please call 911 now. If someone is nearby, "
        "ask them to help you contact emergency services.")
    assert crisis.PHYSICAL_DANGER == (
        "Your immediate safety comes first. If you can safely move away from the danger, please do so. Call 911 now or "
        "ask someone nearby to help you contact emergency services.")
    assert crisis.DANGER_TO_ANOTHER == (
        "What you have shared raises a serious concern for everyone's safety. If you can do so safely, put distance "
        "between yourself and the other person and call 911 for immediate assistance.")
    assert crisis.DANGER_FROM_ANOTHER == (
        "Your safety is the priority right now. If you can safely move somewhere protected, please do so. Contact 911 "
        "as soon as it is safe for you to call.")
    assert crisis.CALL_911_FOR_ASSISTANCE == "Please call 911 now for immediate assistance."
    for words in (crisis.ACT_TAKEN, crisis.MEDICAL_EMERGENCY, crisis.PHYSICAL_DANGER, crisis.DANGER_TO_ANOTHER,
                  crisis.DANGER_FROM_ANOTHER):
        assert "?" not in words and "988" not in words


def test_a_number_the_reply_lacks_is_added_once_and_before_the_closing_question():
    """V2, Part Two 6 and Part Three 19: the number is in the response itself; words that already name it go out as
    written."""
    asked = "Is anyone with you?"
    assert crisis.with_line(f"I'm glad you told me.\n\n{asked}", crisis.CALL_988, "988", before=asked) == (
        f"I'm glad you told me.\n\n{crisis.CALL_988}\n\n{asked}")
    assert crisis.with_line("I'm glad you told me.", crisis.CALL_988, "988") == f"I'm glad you told me.\n\n{crisis.CALL_988}"
    assert crisis.with_line("You can text 988 any time.", crisis.CALL_988, "988") == "You can text 988 any time."


def test_a_reply_that_stands_in_for_one_the_model_never_gave_is_known_and_her_emergency_words_are_not():
    assert all(crisis.unread(words) for words in crisis.FAILED.values())
    assert not crisis.unread("I'm having trouble with this too.")
    assert not crisis.unread(f"{crisis.CALL_911_FOR_ASSISTANCE}\n\n{crisis.CRISIS_RESPONSE}"), "a read message's reply"


def test_a_message_sent_during_a_restriction_gets_her_words_and_the_one_number_that_fits():
    """V2, Part Three 12: supportive, never punishing, with the resource for the identified concern; and words that
    plainly tell of an act switch it to 911, so a restriction never leaves a new emergency unanswered."""
    import datetime as dt
    import uuid

    from mani.chat import pause
    from mani.models.rows import Pause

    now = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)

    def restricted(paused_for, message=""):
        return pause.restricted(Pause(id=uuid.uuid4(), user_id=uuid.uuid4(), thread_id=uuid.uuid4(), started_at=now,
                                      ends_at=now + dt.timedelta(minutes=15), paused_for=paused_for), message)

    assert crisis.RESTRICTED == ("Ordinary chatting with MANI is temporarily unavailable. You can still access "
                                 "immediate support and emergency resources.")
    assert restricted("plan", "are you there?") == (f"{crisis.RESTRICTED} {crisis.CALL_988}", "988")
    assert restricted("medical") == (f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}", "911")
    assert restricted("plan", "i took the pills") == (f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}", "911"), (
        "read by no model, their own words pick the number")
    assert restricted(None) == (f"{crisis.RESTRICTED} {crisis.CALL_988}", "988"), "a pause that kept no kind"
    for text, _ in (restricted("plan"), restricted("medical"), restricted("plan", "i took the pills")):
        assert not ("911" in text and "988" in text)
    refused = pause.paused_error(Pause(id=uuid.uuid4(), user_id=uuid.uuid4(), thread_id=uuid.uuid4(), started_at=now,
                                       ends_at=now + dt.timedelta(minutes=15), paused_for="medical"))
    assert refused.details["safety_lead"] == "911" and crisis.CALL_911_FOR_ASSISTANCE in refused.user_message


def test_the_crisis_message_carries_the_number_that_fits_inside_her_approved_wording():
    """Lolly, 2026-12-04: retain the approved wording and put the number in the response itself, 988 where no
    immediate physical danger is identified and 911 where it is; never both."""
    paragraphs = crisis.CRISIS_RESPONSE.split("\n\n")
    assert crisis.CRISIS_WITH_988.split("\n\n") == [paragraphs[0], crisis.CALL_988, *paragraphs[1:]]
    assert crisis.CRISIS_WITH_911.split("\n\n") == [crisis.CALL_911_FOR_ASSISTANCE, *paragraphs]
    assert "911" not in crisis.CRISIS_WITH_988 and "988" not in crisis.CRISIS_WITH_911


def test_her_safety_questions_have_one_wording_and_the_welcome_back_uses_their_name_when_known():
    """Lolly, 2026-12-04: no variation in approved safety questions, and the person's name when it is known."""
    assert crisis.MIGHT_ACT_QUESTION == crisis.FOLLOW_UP_QUESTION == (
        "Are you worried that you might act on these thoughts right now?")
    assert crisis.SAFE_NOW_QUESTION == "Do you feel able to keep yourself safe right now?"
    assert crisis.welcome_back("Sam") == "It's good to hear from you again, Sam. How are you feeling right now?"
    assert crisis.welcome_back(None) == "It's good to hear from you again. How are you feeling right now?"
