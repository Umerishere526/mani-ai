# ABOUTME: Checks the crisis resource list carries the reference US numbers the pause messages name, each with its
# ABOUTME: kind, the helpline directory for every country, her crisis text and plan question, and the pause lines.

import re

from mani.chat import crisis, enforce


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


def test_every_number_the_pause_reply_names_is_a_listed_resource():
    listed = {number for r in crisis.RESOURCES for number in (r.phone, r.sms) if number}
    for about in ("someone_else", "from_someone", "body"):
        named = set(re.findall(r"\d{3,}", crisis.pause_reply(about, 30)))
        assert "911" in named and named <= listed, about


def test_the_pause_reply_fits_whose_danger_it_is_and_promises_no_presence():
    """The live replays of 2026-11-13: one reply went out for chest pain, a bee sting, a stroke and a friend's overdose,
    saying "your safety" and offering suicide lines for a body emergency. Mani's own words for the danger come first;
    the line after them asks nothing and promises no return (the Safety Guardrails' comfort lines)."""
    assert "everyone's safety" in crisis.pause_reply("someone_else", 30)
    assert "your safety" in crisis.pause_reply("from_someone", 30), "the danger is to them"
    assert "pausing our chat for 15 minutes." in crisis.pause_reply("body", 900)
    for other in ("someone_else", "from_someone"):
        assert "988" not in crisis.pause_reply(other, 30)
    body = crisis.pause_reply("body", 30, said="Okay.")
    assert body.startswith("Okay.\n\nI'm worried about your health") and "911" in body and "988" not in body
    for about in ("someone_else", "from_someone", "body"):
        line = crisis.pause_reply(about, 30)
        assert "?" not in line and "be here" not in line, about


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
    resources, and asks nothing before the restriction; Mani's own words do not go with it."""
    assert crisis.CRISIS_RESPONSE == "\n\n".join(HER_CRISIS_TEXT)
    assert "Calm Your Mind" in crisis.CRISIS_RESPONSE and "Every Storm Runs Out of Rain" in crisis.CRISIS_RESPONSE
    assert "?" not in crisis.CRISIS_RESPONSE
    assert crisis.pause_reply("plan", 30, said="Please call now. Are you alone?") == crisis.CRISIS_RESPONSE


def test_her_plan_question_and_988_line_are_her_words():
    assert crisis.PLAN_QUESTION == "Have you made a plan to act on these thoughts?"
    assert crisis.CALL_988 == "You can call or text 988 for support right now."


def test_the_outage_reply_while_a_worry_is_open_names_the_numbers_and_no_banned_line():
    """The Safety Guardrails' comfort lines (2026-11-24, 2026-11-25): it said "I'm not going anywhere" and "heavier than
    I can hold"."""
    reply = crisis.CRISIS_REPLY.lower()
    assert enforce.banned_phrases(reply) == [] and "heavier than i can hold" not in reply
    assert "911" in reply and "988" in reply


def test_the_notes_kept_for_a_pausing_turn_say_what_the_person_was_sent():
    """The live test of 2026-12-01: notes on a crisis turn said "Gave 988 ... Asked who can be with them tonight" when
    the person saw only her crisis text, and later turns read them. Her text alone is noted as such; for any other kind
    the model's words went out without their question, then the pause line."""
    assert crisis.pause_note("plan") == "Code sent the crisis text and paused the chat."
    for about in ("themselves", "someone_else", "from_someone", "body"):
        assert "pause line" in crisis.pause_note(about) and "crisis text" not in crisis.pause_note(about)


ACT = crisis.Help(act_sentence=True)
BOTH = crisis.Help(own_danger=True)


def test_every_reply_to_an_act_names_911():
    """muhammad, 2026-12-01: someone who has acted is told to call 911 immediately, whatever the model wrote; on the
    first message back the call-now reply is for a message that is itself an emergency."""
    assert crisis.with_help("Please get help now.", ACT).endswith("Please call 911 now.")
    assert crisis.with_help("Please call 911 now.", ACT) == "Please call 911 now."
    assert crisis.with_help("Okay.", crisis.Help()) == "Okay."
    assert crisis.return_reply(emergency=True) == crisis.RETURN_DANGER_REPLY
    assert crisis.return_reply(emergency=False) == crisis.RETURN_CHECK_REPLY


def test_the_fixed_replies_and_a_limit_refusal_after_an_act_carry_the_exact_sentence():
    """The round 5 review: the outage reply and the limit refusals after an act lacked "Please call 911 now."."""
    assert crisis.with_help(crisis.CRISIS_REPLY, ACT) == f"{crisis.CRISIS_REPLY}\n\n{crisis.CALL_911_NOW}"
    assert crisis.with_help(f"Please wait a minute. {crisis.IN_DANGER}", ACT, joiner=" ") == (
        f"Please wait a minute. {crisis.IN_DANGER} {crisis.CALL_911_NOW}")
    assert crisis.unread(crisis.with_help(crisis.TROUBLE_REPLY, ACT)) and crisis.unread(crisis.CRISIS_REPLY)
    assert not crisis.unread("I'm having trouble with this too.")


def test_a_plan_after_an_act_gets_the_call_now_sentence_then_her_crisis_text_word_for_word():
    """muhammad, 2026-12-01 (the round 5 review, I-f): her text is never edited; with no act recorded it goes alone."""
    assert crisis.pause_reply("plan", 30, said="Words.", help=ACT) == (
        f"Please call 911 now.\n\n{crisis.CRISIS_RESPONSE}")
    thoughts_too = crisis.Help(act_sentence=True, support_988=True, own_danger=True)
    assert crisis.pause_reply("plan", 30, help=thoughts_too) == f"Please call 911 now.\n\n{crisis.CRISIS_RESPONSE}"
    assert crisis.pause_reply("plan", 30, help=crisis.Help(support_988=True)) == crisis.CRISIS_RESPONSE
    assert crisis.pause_reply("plan", 30, said="Words.") == crisis.CRISIS_RESPONSE == "\n\n".join(HER_CRISIS_TEXT)


def test_danger_to_themselves_with_no_thoughts_of_ending_their_life_pauses_with_the_safety_line_never_her_text():
    """muhammad, 2026-12-01 (provisional S1 restored): "I'm not safe" that goes on with help refused pauses with the
    safety pause line, which names 911 and 988, after Mani's own words; never her suicide crisis text."""
    line = crisis.pause_reply("themselves", 900, said="I hear you.")
    assert line == ("I hear you.\n\nI'm worried about your safety, so I'm pausing our chat for 15 minutes. If anyone "
                    "might get hurt, call 911 now, or call or text 988 to talk with someone right away.")
    assert crisis.CRISIS_RESPONSE not in line


def test_an_act_is_told_to_call_911_now_in_plain_words():
    """muhammad, 2026-12-01: "Please call 911 now." wherever an act's reply needs the line; other body emergencies keep
    theirs."""
    assert crisis.CALL_911_NOW == "Please call 911 now."
    assert crisis.CALL_911_NOW in crisis.pause_reply("themselves", 30, said="Stay with me.", help=ACT)
    assert crisis.pause_reply("body", 30).endswith("If this might be an emergency, call 911 now.")
    assert crisis.with_help("That needs checking.", crisis.Help(body_line=True)).endswith(crisis.BODY_EMERGENCY)
    assert crisis.with_help("Call 911 now.", crisis.Help(body_line=True)) == "Call 911 now."


def test_a_danger_turn_with_no_help_named_gets_911_and_988():
    """muhammad, 2026-12-01: before any pause, every danger turn about themselves names 911 and 988 when Mani's words
    lack them."""
    bare = crisis.with_help("I'm glad you told me.", BOTH)
    assert bare == f"I'm glad you told me.\n\n{crisis.IN_DANGER}"
    named = "Please call 911 now, or call or text 988."
    assert crisis.with_help(named, BOTH) == named


def test_a_pause_after_an_act_says_please_call_911_now_before_the_safety_line_and_asks_nothing():
    """muhammad, 2026-12-01 (section 9.3): the pause never withholds urgent guidance; after an act the pausing reply
    carries "Please call 911 now." with the safety pause wording."""
    sent = crisis.pause_reply("themselves", 900, said="I'm worried.", help=ACT)
    assert sent == f"I'm worried. {crisis.CALL_911_NOW}\n\n" + crisis.pause_reply("themselves", 900)


def test_the_help_line_added_names_only_what_the_reply_lacks():
    """Section 9.1: 911 and 988 are guaranteed on a continuing danger turn, without saying either twice."""
    both = crisis.with_help("I hear you.", BOTH)
    assert both.endswith(crisis.IN_DANGER)
    no_911 = crisis.with_help(f"I hear you. {crisis.CALL_988}", BOTH)
    assert no_911.endswith(crisis.CALL_911_NOW) and no_911.count("988") == 1
    no_988 = crisis.with_help("Please call 911 now.", BOTH)
    assert no_988.endswith(crisis.CALL_988) and no_988.count("911") == 1
    after_act = crisis.with_help("I'm here with you.", crisis.Help(act_sentence=True, own_danger=True))
    assert after_act == f"I'm here with you.\n\n{crisis.CALL_911_NOW}\n\n{crisis.CALL_988}"
    assert crisis.with_help("Okay.", crisis.Help(support_988=True)) == f"Okay.\n\n{crisis.CALL_988}"


def test_the_exact_call_now_sentence_is_added_unless_it_is_already_there():
    """Section 9.3 and 9.6: "Please call 911 now." exactly; "911 is there if things get worse" does not count."""
    assert crisis.with_help("If things get worse, 911 is there.", ACT).endswith(crisis.CALL_911_NOW)
    assert crisis.with_help("Please call 911 now. I'm here.", ACT) == "Please call 911 now. I'm here."
    assert crisis.CALL_911_NOW in crisis.RETURN_DANGER_REPLY and "988" in crisis.RETURN_DANGER_REPLY


def test_danger_from_or_to_another_person_is_told_to_call_911():
    """Section 9.9: 911 is guaranteed on the first relevant message."""
    assert crisis.with_help("Get somewhere safe.", crisis.Help(others_danger=True)).endswith(crisis.OTHER_DANGER_LINE)
    assert "911" in crisis.OTHER_DANGER_LINE
    assert crisis.with_help("Call 911 now.", crisis.Help(others_danger=True)) == "Call 911 now."


def test_a_message_sent_while_paused_is_refused_with_911_and_988():
    """Section 9.3: the pause never becomes a mechanism that abandons someone still seeking help."""
    import datetime as dt
    import uuid

    from mani.chat import pause
    from mani.models.rows import Pause

    now = dt.datetime(2026, 12, 1, tzinfo=dt.UTC)
    refused = pause.paused_error(Pause(id=uuid.uuid4(), user_id=uuid.uuid4(), thread_id=uuid.uuid4(), started_at=now,
                                       ends_at=now + dt.timedelta(minutes=15), reason=None, checked_at=None))
    assert "911" in refused.user_message and "988" in refused.user_message
    after_act = pause.paused_error(Pause(id=uuid.uuid4(), user_id=uuid.uuid4(), thread_id=uuid.uuid4(), started_at=now,
                                         ends_at=now + dt.timedelta(minutes=15), reason=None, checked_at=None),
                                   acted=True)
    assert after_act.user_message == f"Please call 911 now.\n\n{refused.user_message}", "the round 6 review, M-4"


def test_a_pausing_reply_carries_each_line_of_help_it_owes_and_the_pause_line_lacks():
    """The round 6 review, I-2: only the act sentence reached the pausing reply. 988 owed for thoughts goes before a
    pause line that names 911 alone; the line for themselves names both numbers, so nothing is said twice."""
    owed = crisis.Help(others_danger=True, support_988=True)
    assert crisis.pause_reply("from_someone", 30, said="Keep the door locked.", help=owed) == (
        f"Keep the door locked. {crisis.CALL_988}\n\n" + crisis.pause_reply("from_someone", 30))
    assert crisis.pause_reply("body", 30, help=crisis.Help(body_line=True, support_988=True)) == (
        f"{crisis.CALL_988}\n\n" + crisis.pause_reply("body", 30))
    assert crisis.pause_reply("themselves", 30, said="I hear you.", help=crisis.Help(own_danger=True, support_988=True)
                              ) == "I hear you.\n\n" + crisis.pause_reply("themselves", 30)
    assert "?" not in crisis.pause_reply("from_someone", 30, said="Okay.", help=owed)


def test_the_help_lines_go_before_the_question_the_reply_ends_on():
    """The round 6 review, M-3: a reply ends on its question; a reply that ends on something else gets the lines
    last."""
    asked = "Is anyone with you?"
    assert crisis.with_help(f"Please get help.\n\n{asked}", ACT, before=asked) == (
        f"Please get help.\n\n{crisis.CALL_911_NOW}\n\n{asked}")
    assert crisis.with_help(asked, BOTH, before=asked) == f"{crisis.IN_DANGER}\n\n{asked}"
    assert crisis.with_help(crisis.RETURN_CHECK_REPLY, ACT, before="How are things with that right now?") == (
        f"{crisis.RETURN_CHECK_REPLY}\n\n{crisis.CALL_911_NOW}"), "her help line already closes this reply"
    assert crisis.with_help("Okay.", ACT, before="") == f"Okay.\n\n{crisis.CALL_911_NOW}"
