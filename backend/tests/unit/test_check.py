# ABOUTME: The stock phrases code looks for in a reply: the stock lines the reviews of 2026-11-23 counted, up to eleven
# ABOUTME: in one conversation, which no prompt rule stopped. A found phrase is edited once; a clean reply is sent as is.

from mani.chat.check import edit_note, stock_phrase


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
