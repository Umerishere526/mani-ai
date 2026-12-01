# ABOUTME: Checks the reply repair's detection and guard rails: which broken rules code finds, and which repairs may be
# ABOUTME: sent, so a repair that adds a question, loses a number or a draft, grows, or leaves the question closed is not.
from __future__ import annotations

import pytest

from mani.chat import check
from mani.chat.reply import Question, Safety, TurnReply


def reply(text: str, ask: str = "", level: str = "none") -> TurnReply:
    return TurnReply(text=text, safety=Safety(level=level, about="themselves" if level != "none" else None), notes="",
                     question=Question(ask=ask))


@pytest.mark.parametrize(("text", "ask", "found"), [
    # muhammad's tester, 2026-11-25.
    ("Lost her.", "What does losing her mean: that she died, or that you aren't together anymore?", "a choice"),
    ("You told me about the trip.", "Is that something you've wondered about yourself too?", "yes or no"),
    ("Understanding and being upset can sit in the same person.", "How did that make you feel?", "figure of speech"),
    ("That's the part with the weight in it.", "", "figure of speech"),
    ("You're not stuck on information.", "What matters most to you?", "reading said as fact"),
    ("She hasn't reached out.", "When a stretch goes by and she hasn't reached out, what happens in you?", "odd"),
    ("Last to hear, every time.", "When did it last happen, and how did you find out?", "two questions in one"),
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


def test_only_a_repair_that_changes_what_it_was_asked_to_is_sent():
    before = reply("Lost her. That's hard.", "Did she die, or did you break up?")
    assert check.acceptable(before, check.Repaired(text="Lost her. That's hard.", ask="What happened with her?"))
    assert not check.acceptable(before, check.Repaired(text="Lost her. That's hard.", ask="Did she leave?"))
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


def test_he_or_she_for_someone_whose_gender_they_never_gave_is_named():
    """The 2026-11-25 regression run: "he" for a boss and a landlord in four scenarios."""
    guessed = reply("That keeps happening.", "What does he say when you push back?")
    assert any('says "he"' in p for p in check.problems(guessed, "my boss adds work", "my boss adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "my dad adds work", "my dad adds work"))
    assert not any('says "he"' in p for p in check.problems(guessed, "x", "my boss... he never listens"))


def test_a_reading_the_model_lists_is_repaired_unless_it_is_said_as_a_possibility():
    """The model names the sentences that go beyond what they said; code repairs the ones stated as fact (muhammad,
    2026-11-25: assumptions presented as facts)."""
    flat = reply("You said she never calls. She doesn't care about the friendship.", "What would you want her to know?")
    flat = flat.model_copy(update={"readings": ["She doesn't care about the friendship."]})
    named = check.problems(flat)
    assert len(named) == 1 and "as if it were fact" in named[0]
    soft = reply("You said she never calls. I wonder if it feels like she doesn't care.", "What would you want her to know?")
    soft = soft.model_copy(update={"readings": ["I wonder if it feels like she doesn't care."]})
    assert check.problems(soft) == []


def test_a_reply_that_makes_more_than_one_guess_about_them_is_named():
    """muhammad's tester (2026-11-30): "I wonder if… It might be that…" in one reply, and again in later ones."""
    stacked = reply("I wonder if seeing that shook you. It might be that death has been on your mind since then.",
                    "How has it been since then?")
    named = check.problems(stacked)
    assert len(named) == 1 and "2 guesses" in named[0]
    assert check.problems(reply("I wonder if seeing that shook you.", "How has it been since then?")) == []
    in_a_set = stacked.model_copy(update={"stage": "belief"})
    assert check.problems(in_a_set) == []


def test_a_directive_reply_to_what_they_added_that_asks_nothing_is_named():
    """muhammad's tester (2026-11-30): "I am scared of life" after two "I don't know" was answered with "You can say more
    whenever you want to", and the person was left with nothing to answer."""
    hanging = reply("Scared of life itself. You can say more whenever you want to.", "")
    hanging = hanging.model_copy(update={"question": Question(latest="adds_more", ask="")})
    named = check.problems(hanging, directive=True)
    assert len(named) == 1 and "asks nothing" in named[0]
    assert check.problems(hanging) == []
    asks = hanging.model_copy(update={"question": Question(latest="adds_more", ask="When did it start?")})
    assert check.problems(asks, directive=True) == []
    for latest in ("wants_to_stop", "frustrated", "asks_mani"):
        assert check.problems(hanging.model_copy(update={"question": Question(latest=latest, ask="")}), directive=True) == []
    assert check.problems(hanging.model_copy(update={"stage": "belief"}), directive=True) == []
    assert check.problems(hanging.model_copy(update={"action": "offer"}), directive=True) == []


def test_a_repair_may_add_the_open_question_a_reply_left_out_but_never_a_closed_one():
    before = reply("Scared of life itself. You can say more whenever you want to.", "")
    assert check.acceptable(before, check.Repaired(text="Scared of life itself.", ask="When does it show up most?"))
    assert not check.acceptable(before, check.Repaired(text="Scared of life itself.", ask="Is it worse at night?"))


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


def test_an_offer_is_never_counted_as_guesses_about_the_person():
    """The same chat: "ABCDE is a short set of questions that could help" was named a guess, and the repair took the set's
    name out of the offer."""
    lead_in = reply("Maybe saying no feels risky. ABCDE is a short set of questions that could help with that thought.", "")
    lead_in = lead_in.model_copy(update={"action": "offer", "framework": "abcde"})
    assert check.problems(lead_in) == []
    assert check._guesses("ABCDE is a short set of questions that could help with that.") == []
