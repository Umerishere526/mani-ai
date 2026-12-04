# ABOUTME: Checks the reply repair's detection and guard rails: which broken rules code finds, and which repairs may be
# ABOUTME: sent, so a repair that adds a question, loses a number or a draft, or grows is not.
from __future__ import annotations

import pytest

from mani.chat import check
from mani.chat.reply import Question, Safety, Said, TurnReply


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


def test_a_sentence_that_hands_them_their_own_message_back_is_named_outside_a_set():
    """Testers (2026-11-25): replies opened by repeating the person's message."""
    said = "I'm very sad and angry because she didn't take my side, even though she knew me longer. I feel betrayed."
    echo = reply("You feel betrayed because she has known you longer and still didn't take your side.",
                 "What did she say?")
    named = check.problems(echo, said)
    assert len(named) == 1 and "repeats what they just said" in named[0]
    assert check.problems(reply("Being left out by her, of all people, sounds painful.", "What did she say?"), said) == []
    in_set = echo.model_copy(update={"stage": "activate"})
    assert check.problems(in_set, said) == []


RESTATED = [
    # manasa's Reflective chats of the 2026-12-03 build, which she rated 5/10 and 6/10 as scripted.
    ("It feels pretty true when I think about it that way. I’m still nervous she’ll think I’m hesitating, but I can "
     "tell her I want the project and ask how she wants me to handle the report at the same time.",
     "You can still feel nervous about her reaction and be clear that you want the project. Asking about the report "
     "can be part of that same conversation."),
    ("I’m worried I’ll say yes and then miss a deadline on something I already own. I’m behind on a client report "
     "that’s due Friday, and I don’t know how much of my time this new project would take.",
     "Not knowing how much time the new project would take makes it hard to judge whether you can meet Friday’s "
     "deadline."),
    ("Yeah, I think so. I just don’t want to turn it into a whole serious talk. We’re getting coffee Saturday, and "
     "I’d like to be able to bring it up without making things weird between us.",
     "You’re hoping to bring it up without making it a big, serious conversation."),
]
HER_ACKNOWLEDGEMENTS = [
    # Lolly's threshold conversations: each says back what they told her and adds something of its own.
    ("I have spoken to him nicely, saying I am not sure I can get it done in time. He says yes, you can. Or he will "
     "not tell me about a deadline until a few minutes before the deadline and say just get it done.",
     "You've already tried communicating your limitations, and he dismisses them. That tells me that simply asking for "
     "more time may not be enough."),
    ("well my friends were telling me how one has the perfect relationship, one has the perfect job and the other has "
     "a perfect marriage",
     "As your friends were sharing what was going well in their lives, your attention seems to have shifted toward "
     "what you felt was missing in yours."),
    ("I hate it. I feel frustrated and annoyed. I resent doing the work.",
     "You're completing the work, but the way it's assigned is creating resentment. Continuing as you have carries an "
     "emotional cost, while pushing back may carry a professional cost."),
    ("its not who its when i do it all the time, i do at home, at work, with friends, with colleagues, with strangers "
     "i am constantly comparing myself to others and i never seem to measure up to anyone",
     "So the problem isn't who you're with. It's the habit of measuring yourself against others, wherever you are."),
]


@pytest.mark.parametrize(("said", "text"), RESTATED)
def test_an_opening_line_that_gives_their_message_back_in_nearly_their_words_is_named(said, text):
    """An acknowledgement is welcome in every style (muhammad, 2026-12-04); one that only returns their words, in
    other forms of the same words, is the fault manasa called scripted. Word endings do not hide it."""
    named = check.problems(reply(text, "What would help?"), said)
    assert named and all("repeats what they just said" in problem for problem in named)
    assert text.split(". ")[0] in named[0], "the opening line is the one named first"


@pytest.mark.parametrize(("said", "text"), HER_ACKNOWLEDGEMENTS)
def test_an_acknowledgement_that_adds_something_of_its_own_is_left_alone(said, text):
    assert check.problems(reply(text, "What would help?"), said) == []


def test_he_or_she_for_someone_whose_gender_they_never_gave_is_named():
    """The 2026-11-25 regression run: "he" for a boss and a landlord in four scenarios."""
    guessed = reply("That keeps happening.", "What does he say when you push back?")
    assert any('says "he"' in p for p in check.problems(guessed, "my boss adds work", "my boss adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "my dad adds work", "my dad adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "x", "my boss... he never listens"))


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


def test_a_word_and_its_ing_form_count_as_the_same_word_when_the_plain_form_ends_in_e():
    """Review of PR 66, 2026-12-04: "hope" and "hoping" came out as different words, so "You're hoping the move goes
    fine" passed as an opening of Mani's own."""
    from mani.chat import check

    assert check.echoes("You're hoping the move goes fine.", "i hope the move goes fine", share=check.OPENING_ECHO_SHARE)
