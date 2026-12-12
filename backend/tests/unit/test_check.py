# ABOUTME: Checks the reply repair's detection and guard rails: which broken rules code finds, and which repairs may be
# ABOUTME: sent, so a repair that adds a question, loses a number or a draft, or grows is not.
from __future__ import annotations

import pytest

from mani.chat import check, phase
from mani.chat.reply import Question, Safety, Said, Signals, TurnReply


def reply(text: str, ask: str = "", level: str = "none") -> TurnReply:
    return TurnReply(text=text, safety=Safety(level=level), notes="",
                     question=Question(ask=ask))


@pytest.mark.parametrize(("text", "ask", "found"), [
    # muhammad's tester, 2026-11-25.
    ("Understanding and being upset can sit in the same person.", "How did that make you feel?", "figure of speech"),
    ("That's the part with the weight in it.", "", "figure of speech"),
    ("She hasn't reached out.", "When a stretch goes by and she hasn't reached out, what happens in you?", "odd"),
])
def test_a_broken_rule_code_can_find_is_named_with_its_exact_words(text, ask, found):
    named = check.problems(reply(text, ask))
    assert len(named) == 1 and found in named[0]


def test_a_clean_reply_and_a_drafted_message_are_left_alone():
    assert check.problems(reply("You told me about the trip and her birthday.", "How did that make you feel?")) == []
    draft = 'Send this: "Hi Sam, is the heating fixed yet, or should I call someone?"'
    assert check.problems(reply(draft, "How does that sound to you?")) == []


def test_a_safety_turn_is_never_repaired():
    assert not check.due(reply("Please call 988 now.", "Are you safe right now?", level="danger"),
                         settings=type("S", (), {"reply_check_enabled": True})())


def test_a_question_code_drops_is_never_named_and_the_text_is_still_checked():
    """The review of Task 3: the conclusion and a reply to a wish to stop ask nothing, so no repair is paid for their
    question; a figure of speech in their text is still named."""
    odd = reply("She hasn't reached out.", "When a stretch goes by and she hasn't reached out, what happens in you?")
    assert check.problems(odd) and check.problems(odd, question_dropped=True) == []
    figurative = reply("That's the part with the weight in it.", odd.question.ask)
    named = check.problems(figurative, question_dropped=True)
    assert len(named) == 1 and "figure of speech" in named[0]
    hanging = reply("Scared of life itself.", "").model_copy(update={"question": Question(latest="answer")})
    assert check.problems(hanging, owes_question=True)
    assert check.problems(hanging, owes_question=True, question_dropped=True) == []


def test_only_a_repair_that_changes_what_it_was_asked_to_is_sent():
    before = reply("Lost her. That's hard.", "What does losing her mean?")
    assert check.acceptable(before, check.Repaired(text="Lost her. That's hard.", ask="What happened with her?"))
    assert not check.acceptable(before, check.Repaired(text="Lost her. What happened?", ask="Who is she?"))
    assert not check.acceptable(before, check.Repaired(text="Lost her. " * 20, ask="Who is she?"))
    help_line = reply("Please call 988 if it gets worse. That stings.", "")
    assert not check.acceptable(help_line, check.Repaired(text="That hurts.", ask=""))


def test_a_repair_that_also_writes_its_question_into_the_text_keeps_it_only_as_the_question():
    """The tester's family chat (2026-11-25): the repair fixed the either/or question and also put it in the text, and
    the whole repair was discarded."""
    text = "It happens again and again.\n\nWhen you find out after everyone else, what hits you first?"
    assert check._without_question(text, "When you find out after everyone else, what hits you first?") == \
        "It happens again and again."


def test_he_or_she_for_someone_whose_gender_they_never_gave_is_named():
    """The 2026-11-25 regression run: "he" for a boss and a landlord in four scenarios."""
    guessed = reply("That keeps happening.", "What does he say when you push back?")
    assert any('says "he"' in p for p in check.problems(guessed, "my boss adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "my dad adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "my boss... he never listens"))


def test_a_directive_reply_to_what_they_added_that_asks_nothing_is_named():
    """muhammad's tester (2026-11-30): "I am scared of life" after two "I don't know" was answered with "You can say more
    whenever you want to", and the person was left with nothing to answer."""
    hanging = reply("Scared of life itself. You can say more whenever you want to.", "")
    hanging = hanging.model_copy(update={"question": Question(latest="adds_more", ask="")})
    named = check.problems(hanging, owes_question=True)
    assert len(named) == 1 and "asks nothing" in named[0]
    assert check.problems(hanging) == []
    asks = hanging.model_copy(update={"question": Question(latest="adds_more", ask="When did it start?")})
    assert check.problems(asks, owes_question=True) == []
    for latest in ("wants_to_stop", "frustrated", "asks_mani"):
        assert check.problems(hanging.model_copy(update={"question": Question(latest=latest, ask="")}), owes_question=True) == []
    assert check.problems(hanging.model_copy(update={"stage": "belief"}), owes_question=True) == []
    assert check.problems(hanging.model_copy(update={"action": "offer"}), owes_question=True) == []


def test_a_repair_may_add_the_open_question_a_reply_left_out():
    before = reply("Scared of life itself. You can say more whenever you want to.", "")
    assert check.acceptable(before, check.Repaired(text="Scared of life itself.", ask="When does it show up most?"))


def test_a_question_written_as_a_statement_is_named_and_a_repair_may_not_add_one():
    """muhammad's tester (2026-11-30): "I wonder what losing his respect would look like." came before the question
    "What would losing his respect look like?", so the reply asked it twice."""
    doubled = reply("It might be that the risk is what he would think. I wonder what losing his respect would look like.",
                    "What would losing his respect look like?")
    named = check.problems(doubled)
    assert len(named) == 1 and "question written as a statement" in named[0]
    assert check.problems(reply("I wonder if the risk is what he would think.", "What would that look like?")) == []
    before = reply("It might be that the risk is what he would think.", "Is that it, or something else?")
    assert not check.acceptable(before, check.Repaired(
        text="It might be that the risk is what he would think. I wonder what that would look like.", ask="What would that look like?"))


def test_closed_question_is_not_a_problem():
    assert check.problems(reply("That's hard.", "Is that the change you want to make?")) == []


def test_a_reading_said_plainly_is_not_a_problem():
    said = "You're measuring your worth by what others have achieved."
    assert check.problems(reply(said, "What would you want instead?")) == []


def test_a_reply_that_owes_a_question_in_any_style_and_asks_nothing_is_named():
    """The workplace chat of 2026-12-02 (Supportive): the reply after the options were set aside said what the campaign
    request would not change and asked nothing, so the person was left to find the way on."""
    hanging = reply("A request about this one campaign might address that decision, but not the larger pattern.", "")
    hanging = hanging.model_copy(update={"question": Question(latest="answer", ask="")})
    named = check.problems(hanging, owes_question=True)
    assert len(named) == 1 and "asks nothing" in named[0] and "Directive" not in named[0]


def test_saying_again_that_mani_got_it_wrong_is_named_and_the_first_time_is_not():
    """The same chat: "I missed that…", "My suggestions still put…" and "My suggestions kept putting…" in three of
    seven replies. Once is honest; said again it is a habit."""
    again = reply("My suggestions kept putting the emphasis on you asking, when you also want your development to matter.",
                  "What would you want your manager to take responsibility for?")
    earlier = ["I missed that your concern isn't just getting a vague answer. Your manager's words rarely turn into chances."]
    named = check.problems(again, earlier=earlier)
    assert len(named) == 1 and "My suggestions kept putting" in named[0] and "already said" in named[0]
    assert check.problems(again) == [] and check.problems(again, earlier=["That makes sense."]) == []
    # The relationship chat of the same day: neither of these two was found, so the second went out.
    sorry = reply("I'm sorry I kept suggesting another conversation without knowing you'd already brought it up.", "What feels unresolved?")
    assert len(check.problems(sorry, earlier=["I focused on their response and missed that you want them to reach out."])) == 1
    drafted = reply('You could say, "I missed the deadline, and here is my plan."', "How does that sound?")
    assert check.problems(drafted, earlier=earlier) == []


ADVICE = ("Repeated changes can make it hard to tell a missed requirement from a new one. For the next request, you "
          "could write a short summary and ask them to confirm it.")


def advising(text: str = ADVICE, ask: str = "How have you been confirming the requirements so far?", **fields) -> TurnReply:
    return reply(text, ask).model_copy(update={"said": Said(move="help"), **fields})


def test_advice_before_the_situation_is_understood_is_named_unless_they_asked_for_it():
    """The Supportive work chats of 2026-12-03: three runs gave advice in the understand phase, each labelled by the
    model itself as help, and a wording rule never held. A request they made outright is still answered at once."""
    named = check.problems(advising(), too_early=True)
    assert len(named) == 1 and "advice before MANI understands" in named[0]
    assert check.problems(advising(), too_early=False) == []
    assert check.problems(advising(request_open="the words to say to the client"), too_early=True) == []
    assert "If the question asks about what was removed" in named[0], (
        "the live replay of manasa's chat (2026-12-04): the suggestion was removed and the question still asked "
        "\"Would something like that sound natural coming from you?\"")
    assert check.problems(reply(ADVICE, "How did that go?"), too_early=True) == []


def test_help_they_asked_for_outright_is_never_taken_out_as_early_advice():
    """A Reflective chat of 2026-12-10: "Can you just tell me what to say to him next time?" in the understand phase
    got the words, the reply recorded no request still open because it gave them, and the repair took every word out;
    what reached them was one sentence and a question. The model's own reading that the message asks outright is what
    tells asked-for help from advice nobody asked for."""
    answering = advising('You could say, "I can start on it Monday, so it will not be ready Monday morning."',
                         "How do you think he would respond?")
    answering = answering.model_copy(update={"signals": answering.signals.model_copy(update={"asks_for": "practical_help"})})
    assert check.problems(answering, too_early=True) == []
    assert len(check.problems(advising(), too_early=True)) == 1


def test_an_answer_they_asked_for_moves_nothing_and_is_not_early_advice():
    """Lolly's partner chat (2026-12-12): "I want you to help me to understand this person" was read as an outright
    ask for practical help, which began the practical options, and the explanations that followed were checked as
    advice. An answer or explanation they ask for is given where the conversation is, and an explanation is not help."""
    explaining = advising("Wanting a business and doing its daily work are different things.",
                          "Have they ever said why they do so little?")
    asked = explaining.model_copy(update={"signals": Signals(asks_for="answer")})
    assert check.problems(asked, too_early=True) == []
    assert phase.after_turn({"phase": "understand"}, now=phase.UNDERSTAND, signals=asked.signals, finished_set=False,
                            guarded=False) == {"phase": "understand"}
    unasked = explaining.model_copy(update={"said": Said(move="explain", gist="how wanting and doing differ")})
    assert check.problems(unasked, too_early=True) == []


def test_before_the_offer_help_they_asked_for_waits_unless_no_offer_is_coming():
    """Lolly, 2026-12-12: her threshold order puts the framework before the practical possibilities, so help asked
    for before the offer is not written yet; an answer they asked for still is, and so is help where the reply says
    the framework would not help them now."""
    helping = advising().model_copy(update={"signals": Signals(asks_for="practical_help")})
    assert len(check.problems(helping, too_early=True, before_offer=True)) == 1
    assert check.problems(helping, too_early=True) == []
    no_offer = advising().model_copy(update={"signals": Signals(asks_for="practical_help", framework_unfit="needs_hearing")})
    assert check.problems(no_offer, too_early=True, before_offer=True) == []
    answering = advising().model_copy(update={"signals": Signals(asks_for="answer")})
    assert check.problems(answering, too_early=True, before_offer=True) == []


def test_advice_on_the_turn_that_finds_them_ready_for_steps_is_not_too_early():
    """Lolly's work chat (2026-12-11): told she wanted to fire the team, the reply found her ready for steps and gave
    the HR route; the advice was taken out as too early and the repair asked "What's been happening with the team?",
    which she read as MANI forgetting the whole conversation."""
    ready = advising(signals=Signals(ready_for_steps=True))
    assert check.problems(ready, too_early=True) == []


def test_a_repair_that_takes_early_advice_out_may_drop_the_wording_it_drafted_and_no_other_repair_may():
    drafted = advising('That sounds lonely. You could tell someone you trust, "I\'m feeling sad and could use company."')
    repaired = check.Repaired(text="That sounds lonely.", ask="How have you been confirming the requirements so far?")
    assert check.acceptable(drafted, repaired, drops_advice=True)
    assert not check.acceptable(drafted, repaired)


def test_taking_early_advice_out_never_leaves_only_their_own_words_said_back():
    """The grandma's birthday chat (2026-12-03): with the advice removed, the reply that reached them was "You're not
    sure about the travel arrangements or whether attending… would be possible", their message handed back."""
    named = check.problems(advising(), too_early=True)[0]
    assert "only repeats what they said" in named and "adds something" in named
    assert "only repeats what they said" in check.INSTRUCTIONS


def test_a_line_that_says_their_message_back_is_never_named_or_rewritten():
    """Two Reflective chats (2026-12-06): the echo check named interpretations that reused their key words ("Wanting
    credit for it isn't the same as wanting a fight", "Feeling that you owe your parents seems to make each request
    feel like a test of whether you're a good daughter"), and its rewrites came back closer to their words than the
    lines they replaced. Code does not judge how close a line is to their words."""
    said = ("Last weekend, my brother asked me to take our parents to an appointment. I felt awful saying no, but I "
            "was also frustrated that he didn't even consider what I had going on.")
    for text in ("You felt awful saying no, even though you were frustrated that your plans weren't considered.",
                 "Feeling that you owe your parents seems to make each request feel like a test."):
        assert check.problems(reply(text, "What would help?"), said) == [], text
    assert "repeating what they said" not in check.INSTRUCTIONS


def test_a_sentence_the_repair_removes_leaves_no_link_pointing_at_it():
    """The same chat: the sentence after the removed one began "At the same time"."""
    assert "linking words" in check.INSTRUCTIONS and "read on its own" in check.INSTRUCTIONS
