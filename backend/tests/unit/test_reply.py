# ABOUTME: The turn's reply as the model fills it: a strict JSON schema the providers accept.
# ABOUTME: Read from the schema itself, with no model call.

from openai.lib._pydantic import to_strict_json_schema

from mani.chat.questions import WANTS_TO_STOP
from mani.chat.reply import CORRECTS_MANI, Question, Safety, Signals, TurnReply, Understood, as_sent, shaped
from mani.llm.schema import LibrarySection


def test_the_reply_schema_is_accepted_as_a_strict_json_schema():
    schema = to_strict_json_schema(TurnReply)
    assert set(schema["properties"]) == {"question", "people", "events", "acknowledgement", "feeling_named", "text", "request_open", "said", "action", "framework", "stage",
                                         "safety", "notes", "library", "resource", "title", "signals"}

    # The acknowledgement is written before the text, so the text is what the reply adds.
    assert list(schema["properties"]).index("acknowledgement") < list(schema["properties"]).index("text")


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


def test_the_closed_sets_are_listed_in_the_schema_and_an_odd_value_still_reads():
    """2026-12-09: a reply named the stage "C" where the set's stage is "consequence", and two of 1,714 saved replies
    gave no move. The schema the model fills lists the values; a value outside them still reads, so code sets it
    aside and the person's message is never lost to it."""
    schema = to_strict_json_schema(shaped((), ("activate", "belief")))
    question = schema["$defs"]["Question"]["properties"]
    assert question["latest"]["enum"] == ["answer", "adds_more", "asks_mani", "corrects_you", "frustrated",
                                          "wants_to_stop", "other"]
    assert {WANTS_TO_STOP, CORRECTS_MANI} <= set(question["latest"]["enum"]), "the values code acts on"
    assert question["intent"]["enum"] == ["situation", "feeling", "belief", "wants", "step", "none"]
    assert "help" in schema["$defs"]["Said"]["properties"]["move"]["enum"]
    assert schema["properties"]["stage"]["anyOf"] == [{"type": "string", "enum": ["activate", "belief"]},
                                                      {"type": "null"}]
    assert schema["properties"]["library"]["anyOf"][0]["enum"] == list(LibrarySection)
    for name in ("latest", "intent"):
        assert question[name]["description"], "the description still goes with the values"

    odd = shaped((), ("activate", "belief")).model_validate({
        "text": "x", "safety": {"level": "none"}, "notes": "", "stage": "C", "library": "Money",
        "question": {"latest": "venting", "intent": "curiosity"}, "said": {"move": "nudge"}})
    assert (odd.stage, odd.library, odd.question.latest, odd.said.move) == ("C", "Money", "venting", "nudge")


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


def test_the_framework_is_unfit_only_for_a_reason_the_reply_names():
    """The Supportive work chat (2026-12-03): "they are thinking that i'm unable" was in Mani's notes and the framework
    was still judged unfit. Lolly's chats of 2026-12-12: it was judged unfit twice where the conclusion was about
    another person's conduct, and she saw a framework opportunity in all four, the practical one included. So the
    signal is one of two reasons by name, and neither a practical problem nor a wish to understand someone is one."""
    unfit = to_strict_json_schema(TurnReply)["$defs"]["Signals"]["properties"]["framework_unfit"]
    assert unfit["enum"] == ["", "needs_hearing", "declines_examining"]
    assert "Nothing else makes a framework unfit: not a practical problem, a request for advice" in unfit["description"]
    assert "about another person" in unfit["description"]


def test_being_torn_between_two_things_with_a_fear_of_regret_is_never_read_as_unfit():
    """The grandma's birthday chat (2026-12-03, Reflective): "opportunity of a lifetime" and "I don't want to regret
    either decision" were judged to leave nothing to examine, and the conversation went straight to options. Her
    workplace benchmark offers the framework to a person torn between two things they care about."""
    told = str(to_strict_json_schema(TurnReply))
    assert "torn between two things they care about" in told and "is something a framework can examine" in told


def test_the_safety_judgment_is_described_by_meaning_and_names_no_phrase_to_look_for():
    """muhammad, 2026-12-04, after the client's "Our chat is out of control" ("i am done" about a business partner
    was asked about ending her life): Mani judges what the whole message means and why it was said, in the whole
    conversation, and never concludes from a phrase. So the fields that carry the judgment quote no words of theirs
    to look for. `unclear` keeps the client's own list of unclear answers to her plan question (V2, Decision 3)."""
    fields = Safety.model_fields
    for name in ("level", "says_safe", "kinds", "own_life", "self_harm", "clarified", "resolved"):
        assert '"' not in fields[name].description, name
    for name in ("own_life", "self_harm"):
        assert "whole message" in fields[name].description and "whole conversation" in fields[name].description, name
    assert "never from a word or a phrase" in fields["own_life"].description


def test_the_offer_purpose_is_written_to_the_person_as_you():
    """A Supportive chat of 2026-12-10: after Tell me more, her explanation said "The goal is to help you examine the
    belief that asking for help makes them a bad daughter". Code puts the phrase after "to help you", and the
    description spoke of the person as "them", so the model wrote the phrase about her."""
    told = to_strict_json_schema(TurnReply)["$defs"]["Signals"]["properties"]["offer_purpose"]["description"]
    assert 'said to them as "you" and "your", never "they" or "them"' in told
    assert "as her own goal line does" in told and "evidence that you are inadequate" in told


def test_the_offer_purpose_names_the_belief_in_their_words():
    """Her goal lines name what is examined: "to help you stop turning other people's experiences into evidence that
    you are inadequate"; ours said "explore those concerns"."""
    told = to_strict_json_schema(TurnReply)["$defs"]["Signals"]["properties"]["offer_purpose"]["description"]
    assert "the belief or pattern" in told and "never only their concerns" in told


def _written(**safety) -> TurnReply:
    return TurnReply(acknowledgement="That left you carrying it alone.", text="The timing is the part you can raise.",
                     safety=Safety(level="none", **safety), notes="")


def test_the_acknowledgement_is_shown_in_the_first_two_replies_and_hidden_after():
    """Lolly, 2026-12-11: after the first or second exchange the "I heard you" part is no longer shown to the person,
    and the reply goes to what moves the conversation forward."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    for style, their_messages in (("directive", 1), ("supportive", 2)):
        assert as_sent(_written(), style=style, their_messages=their_messages, on_safety=False).text == both
    later = as_sent(_written(), style="directive", their_messages=3, on_safety=False)
    assert later.text == "The timing is the part you can raise."
    # What Mani wrote is kept for the trace.
    assert later.acknowledgement == "That left you carrying it alone."


def test_supportive_shows_the_acknowledgement_in_every_reply():
    """Her Supportive chats keep one short warm line through the framework and at the conclusion ("I'm glad you're
    feeling better."); two chats of 2026-12-11 hid that line and five like it."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    for their_messages in (1, 3, 17):
        assert as_sent(_written(), style="supportive", their_messages=their_messages, on_safety=False).text == both


def test_a_correction_shows_the_acknowledgement_in_every_style():
    """Lolly, 2026-12-11: corrected, Mani shows in one line what it now understands. A Directive chat the same day
    wrote "The suggested words miss what's stopping you" as the acknowledgement at the seventh reply and it was
    hidden, so the reply never owned the miss."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    corrected = _written().model_copy(update={"question": Question(latest="corrects_you")})
    for style in ("directive", "reflective"):
        assert as_sent(corrected, style=style, their_messages=9, on_safety=False).text == both
        assert as_sent(_written(), style=style, their_messages=9, on_safety=False).text != both


def test_something_heavy_shows_the_acknowledgement_in_every_style():
    """A Reflective chat of 2026-12-14 answered "embarrassed that I was waiting for them" and "lonely even when we're
    talking" in the acknowledgement, where both were hidden, so the replies went on as if she had not said them."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    heavy = _written().model_copy(update={"question": Question(heavy="embarrassed that I was waiting")})
    for style in ("directive", "reflective", "supportive"):
        assert as_sent(heavy, style=style, their_messages=9, on_safety=False).text == both
    assert as_sent(_written(), style="reflective", their_messages=9, on_safety=False).text != both


def test_a_disagreement_shows_the_acknowledgement_in_every_style():
    """muhammad, 2026-12-14: when they accept only part of what Mani said, or none of it, Mani sometimes went on as if
    they had agreed. What it now understands of their view is the acknowledgement, and it reaches them."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    disagreed = _written().model_copy(update={"question": Question(disagrees="yes, but that's not the whole story")})
    for style in ("directive", "reflective", "supportive"):
        assert as_sent(disagreed, style=style, their_messages=9, on_safety=False).text == both


def test_a_safety_conversation_always_shows_the_acknowledgement():
    """Her safety replies respond with care before the question, at any point in a conversation."""
    both = "That left you carrying it alone. The timing is the part you can raise."
    assert as_sent(_written(), style="reflective", their_messages=9, on_safety=True).text == both
    assert as_sent(_written(own_life="thoughts"), style="reflective", their_messages=9, on_safety=False).text == both
    unsure = TurnReply(acknowledgement="I want to be sure I understand.", text="", safety=Safety(level="unsure"), notes="")
    assert as_sent(unsure, style="directive", their_messages=9, on_safety=False).text == "I want to be sure I understand."


def test_reflective_never_shows_the_acknowledgement_outside_safety():
    """Her Reflective workplace chat opens on three replies that are a question alone, and her Reflective personal
    chat on one line that adds something; two Reflective openers of 2026-12-11 said the person's message back. An
    insight still reaches them, because it is written in the text."""
    for their_messages in (1, 2, 5):
        sent = as_sent(_written(), style="reflective", their_messages=their_messages, on_safety=False)
        assert sent.text == "The timing is the part you can raise."


def test_a_wish_to_end_is_never_read_from_thanks_agreement_or_a_plan():
    """muhammad, 2026-12-14: Mani reads their message with the whole conversation, so it never ends a conversation
    with someone who was just talking to it."""
    told = Question.model_fields["latest"].description
    assert "ends the conversation itself" in told
    assert "Thanks, agreement, a plan they state, relief, or being done with one subject is not that" in told


def test_the_reply_reports_what_it_knows_of_each_area_and_never_fills_one_from_what_it_infers():
    """Manasa, 2026-12-15: Mani had established what happened, the belief, the fear and the stakes, and not what she
    had tried, how she was responding or what she wanted. Code holds the offer on this report, so it is theirs to
    have said, never Mani's reading."""
    told = Signals.model_fields["understood"].description
    assert "in a few of their words, from the whole conversation" in told
    assert "Leave one empty while they have not said it; never fill one from what you infer" in told
    assert 'When you asked about one and they could not say, write "could not say"' in told
    areas = Understood.model_fields
    assert list(areas) == ["happened", "tried", "at_stake", "affects", "wants"]
    assert "what was said or done, and by whom" in areas["happened"].description
    assert "how they have handled it before" in areas["tried"].description
    assert "how they are responding to it now" in areas["affects"].description


def test_a_doubt_about_their_worth_a_worry_about_a_step_and_wondering_aloud_are_each_read_for_what_they_are():
    """A Directive chat of 2026-12-15: "maybe I've been fooling myself thinking I have what it takes" was not marked
    heavy and the offer came in that reply; "I'd worry pushing would make me seem difficult" was answered in an
    acknowledgement Directive hid; "I don't even know why I'm so bothered" was read as a request and Mani supplied
    the reason."""
    assert 'counts when it is said as a doubt ("maybe I\'ve been fooling myself"' in Question.model_fields["heavy"].description
    disagrees = Question.model_fields["disagrees"].description
    assert "A step or option you proposed that they do not take up, or take up with a worry about it" in disagrees
    asks = Signals.model_fields["asks_for"].description
    assert 'Wondering aloud about themselves ("I don\'t even know why I\'m so bothered by it") asks you for nothing' in asks
    assert "never supply the reason yourself" in asks
