# ABOUTME: The stock phrases code looks for in a reply: the stock lines the reviews of 2026-11-23 counted, up to eleven
# ABOUTME: in one conversation, which no prompt rule stopped. A found phrase is edited once; a clean reply is sent as is.

from mani.chat.check import americanize, edit_note, repeated_opening, stock_phrase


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


def test_the_edit_note_shows_the_draft_and_asks_for_only_the_phrase_to_change():
    note = edit_note("That's a heavy thing to carry. What happened?", "That's a heavy thing to carry")
    assert "That's a heavy thing to carry. What happened?" in note
    assert "Replace only" in note and "keep every other word and every other field the same" in note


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
