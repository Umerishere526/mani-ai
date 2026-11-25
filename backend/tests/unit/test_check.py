# ABOUTME: The stock lines and repeated openings code looks for in a reply, the note that asks for plain words in their
# ABOUTME: place, and the British spellings made American with their case kept.

import pytest

from mani.chat.check import (
    americanize, analysis_phrase, habit, one_stage_line, questions, repeated_opening, repeated_question, STAGE_LINE,
    stock_note, stock_phrase)
from mani.chat.techniques import line_of, stages_of
from tests.unit.frameworks import REGISTRY


def test_the_stock_lines_of_the_reviews_are_found():
    for reply in ("That's a heavy thing to carry on a shift. What happened?",
                  "That's a rough pair to carry at once.",
                  "That's a hard one. When did it start?",
                  "Sad and lonely is a lot to carry.",
                  "That unfinished talk would hang over anyone.",
                  "That would wear anyone down."):
        assert stock_phrase(reply), reply


def test_a_plain_reply_is_left_alone():
    for reply in ("I'm sorry. What has been happening at work?",
                  "Missing your family on the day itself makes sense. Who would you most want to hear from?",
                  "Hard to say. What did he answer?"):
        assert stock_phrase(reply) is None, reply


def test_the_stock_lines_of_the_reflective_chat_are_found():
    """The live Reflective chat of 2026-11-23 (docs/reviews/2026-11-23-reflective-live-chat-scored.md)."""
    for reply in ("Sad is a heavy thing to be carrying, and you don't have to explain it.",
                  "That's a heavy thing to call yourself.",
                  "You're right, I did skip it, and it's the part that matters most.",
                  "Where does that leave the belief, now that both sides are on the table?",
                  "That's a real shift. One bad meeting isn't the whole picture, and you got there yourself.",
                  "Stronger is a good place to land.",
                  "The doubt is fair too.",
                  "Taking it and saying nothing is its own kind of effort.",
                  "Taking that on alone. That costs something.",
                  "A colleague took the trouble to message you."):
        assert stock_phrase(reply), reply


def test_ordinary_agreement_and_plain_praise_are_left_alone():
    for reply in ("You're welcome to say no to that.", "That's a fair question. Let me answer it.",
                  "Saying no was a big step.", "That was the first start you've made on it.",
                  "It sounds like a good plan for Monday.", "What is the right word for it?"):
        assert stock_phrase(reply) is None, reply


def test_a_sentence_that_opens_the_way_an_earlier_reply_did_is_found():
    """The live chat: "I'd like to understand…" opened four replies and "Monday is still Monday" two."""
    earlier = ["Okay. I'd like to understand what this is like for you.", "Monday is still Monday, though."]
    assert repeated_opening("Something else. I'd like to understand what came after.", earlier) == "I'd like to understand"
    assert repeated_opening("The dread is still there. Monday is still Monday.", earlier) == "Monday is still Monday"


def test_a_new_sentence_and_short_repeats_are_not_found():
    earlier = ["What happened next? How did that feel?", "That helps me see it."]
    assert repeated_opening("What was that like for you today?", earlier) is None
    assert repeated_opening("That helps. Tell me more.", earlier) is None
    assert repeated_opening("Tell me more.", earlier) is None


def test_a_question_meant_to_recur_is_never_a_repeated_opening():
    """The live test of 2026-11-24: "How are you feeling" and the D question were sent back as repeats, and once the
    redraft dropped the feelings question while the feeling buttons still showed."""
    earlier = ["That's settled, then. How are you feeling now?", "What makes it feel so certain that he's angry?"]
    assert repeated_opening("Good to hear. How are you feeling now?", earlier) is None
    assert repeated_opening("What makes it feel so certain this time?", earlier) is None
    assert repeated_opening("How are you feeling now about it.", ["How are you feeling now?"]) is None


def test_a_stage_line_said_again_is_not_a_repeated_opening():
    earlier = ["D is for Dispute. What tells you that's true?"]
    assert repeated_opening("D is for Dispute. Let's look at the other side.", earlier) is None
    assert repeated_opening("E is for Effective new belief. What would you say now?",
                            ["E is for Effective new belief."]) is None
    reframe = "Step 3 is Explore What Makes the Thought Feel True."
    assert repeated_opening(f"{reframe} Take your time.", [f"{reframe} What tells you it is true?"]) is None


def test_british_spellings_become_american_with_their_case_kept():
    assert americanize("She criticised your work, in her favour. Behaviour you'd recognise.") == (
        "She criticized your work, in her favor. Behavior you'd recognize.")
    assert americanize("Criticised. I realise it. A neighbour's colour. Judgement.") == (
        "Criticized. I realize it. A neighbor's color. Judgment.")


def test_a_users_own_word_and_a_past_tense_are_not_damaged():
    assert americanize("You said your mum was centred on the family.") == "You said your mum was centered on the family."


def test_words_that_only_look_british_are_left_alone():
    text = "I promise to exercise advice, not surprise. A rise in demand, the enterprise."
    assert americanize(text) == text


def test_the_lines_from_the_test_chat_and_the_video_are_found():
    assert stock_phrase("Sorry, that was a clumsy way to put it. When did you last talk?") == "that was a clumsy way to put it"
    assert stock_phrase("I truly empathize with what you're feeling.") == "I truly empathize with what you're feeling"
    assert stock_phrase("I understand how you feel.") is not None
    assert stock_phrase("Don't worry, there's a way out.") is not None
    assert stock_phrase("You'll be fine.") is not None


def test_plain_mentions_of_worry_and_understanding_are_left_alone():
    assert stock_phrase("What worries you most about calling her?") is None
    assert stock_phrase("I understand she moved in March.") is None


def test_the_note_quotes_the_line_and_asks_for_plain_words():
    note = stock_note("where does that leave you")
    assert '"where does that leave you"' in note and "plain words" in note and "everything else" in note


def test_a_habit_is_a_stock_line_first_then_a_repeated_opening():
    earlier = ["I'd like to understand the taps."]
    assert habit("That's a lot to carry. I'd like to understand more.", earlier) == "a lot to carry"
    assert habit("I'd like to understand more.", earlier) == "I'd like to understand"
    assert habit("What happens when she rings?", earlier) is None


def test_questions_are_the_sentences_that_ask_in_order():
    text = "You told him to get out. What did you say? And has he spoken to you since? Take your time."
    assert questions(text) == ["What did you say?", "And has he spoken to you since?"]


def test_a_reply_that_asks_nothing_has_no_questions():
    assert questions("You know what you want to say to him now.") == []


@pytest.mark.parametrize("line", ["I hear you, that was hard.", "That makes complete sense.",
                                  "I can imagine how hard that was.", "It sounds like you're navigating a lot."])
def test_the_avoid_phrases_are_stock_lines(line):
    assert stock_phrase(line) is not None


def test_a_plain_that_makes_sense_is_allowed():
    assert stock_phrase("That makes sense. What did he say?") is None


@pytest.mark.parametrize("line", ["so it's sitting badly", "now there's this gap between you", "now there's a gap between you",
                                  "the names don't match how you want to treat him", "a disconnect between them"])
def test_analysis_phrases_are_found(line):
    assert analysis_phrase(line) is not None


@pytest.mark.parametrize("line", ["He was sitting with his phone.", "The scores didn't match."])
def test_near_misses_are_not_analysis_phrases(line):
    assert analysis_phrase(line) is None


def test_an_exact_repeat_is_found_in_other_case_and_punctuation():
    assert repeated_question("OK. What did you say?", ["what did you say ?"]) == "what did you say"


def test_a_different_question_is_not_a_repeat():
    assert repeated_question("What did he say?", ["What did you say?"]) is None


BROTHER_START = ("A is for Activating Event. He keeps asking and has never paid it back. That's the situation we're "
                 "looking at.\n\nB is for Beliefs. You've already put it into words: if you keep giving, he'll never "
                 "stand on his own.\n\nC is for Consequences. What does believing that do to you when he asks?")


def test_only_the_entered_stage_line_is_kept():
    assert one_stage_line(BROTHER_START, "A is for Activating Event.") == (
        "A is for Activating Event. He keeps asking and has never paid it back. That's the situation we're looking "
        "at.\n\nYou've already put it into words: if you keep giving, he'll never stand on his own.\n\nWhat does "
        "believing that do to you when he asks?")


def test_a_line_worded_differently_is_known_by_its_letter():
    assert one_stage_line("B is for Beliefs. You said so. What happens next?", "B is for Belief.") == (
        "B is for Beliefs. You said so. What happens next?")


def test_staying_on_a_stage_keeps_no_line():
    assert one_stage_line("So it's every week. A is for Activating Event. When did it start?", None) == (
        "So it's every week. When did it start?")


def test_a_later_line_goes_and_the_entered_line_opens_the_reply():
    assert one_stage_line("You said it. C is for Consequences. What does it cost you?", "B is for Belief.") == (
        "B is for Belief.\n\nYou said it. What does it cost you?")


def test_a_removed_line_leaves_no_blank_edge():
    assert one_stage_line("C is for Consequences.\nWhat does it cost you?", None) == "What does it cost you?"


def test_the_entered_line_said_twice_is_kept_once():
    assert one_stage_line("B is for Belief. You said it. B is for Belief. What next?", "B is for Belief.") == (
        "B is for Belief. You said it. What next?")


def test_thought_reframe_step_lines_are_stage_lines():
    assert one_stage_line("Step 2 is Name What Makes It Painful. Step 3 is Explore What Makes the Thought Feel True. "
                          "What makes it feel true?", "Step 2 is Name What Makes It Painful.") == (
        "Step 2 is Name What Makes It Painful. What makes it feel true?")


def test_a_line_right_after_a_closing_quote_is_found():
    said = 'You said "never again." C is for Consequences. What does it cost you?'
    assert one_stage_line(said, "C is for Consequences.") == said
    assert one_stage_line(said, "B is for Belief.") == (
        'B is for Belief.\n\nYou said "never again." What does it cost you?')


def test_removing_a_line_leaves_quotes_prices_and_abbreviations_as_written():
    text = 'He said "no, e.g. never." C is for Consequences. It costs $2.50 each time, e.g. lunch.'
    assert one_stage_line(text, None) == 'He said "no, e.g. never." It costs $2.50 each time, e.g. lunch.'
    assert one_stage_line('He said "mine." C is for Consequences.', None) == 'He said "mine."'


def test_a_line_that_is_a_whole_paragraph_leaves_no_empty_paragraph():
    assert one_stage_line("It keeps happening.\n\nC is for Consequences.\n\nWhat does it cost you?", None) == (
        "It keeps happening.\n\nWhat does it cost you?")


def test_a_line_inside_a_sentence_counts_as_the_entered_line_being_said():
    said = "Next, B is for Belief. What did you tell yourself?"
    assert one_stage_line(said, "B is for Belief.") == said


def test_every_stage_intro_of_every_framework_is_a_stage_line():
    """A stage's line is kept or removed only when its intro is a line the pattern knows."""
    for fid in REGISTRY.ids:
        framework = REGISTRY.get(fid)
        for stage in stages_of(framework):
            intro = line_of(framework, stage)
            assert STAGE_LINE.match(intro) and STAGE_LINE.match(intro)["key"], (fid, stage, intro)
