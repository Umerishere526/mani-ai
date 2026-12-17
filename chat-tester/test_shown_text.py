# ABOUTME: Tests that text other people wrote reaches the page as text: nothing a person typed renders as
# ABOUTME: Markdown, and an image in Mani's reply is never one the browser would load.

import shown_text


def test_what_a_person_wrote_keeps_no_markdown_and_its_line_breaks():
    typed = "![](https://example.com/p.png) [bank](https://example.com) *hi*\n$x$ :red[y] 1. a_b"
    escaped = shown_text.plain(typed)
    assert escaped.replace("\\", "").replace("  \n", "\n") == typed
    for mark in "![]()*$:_.":
        assert all(escaped[i - 1] == "\\" for i, c in enumerate(escaped) if c == mark)


def test_manis_reply_keeps_its_formatting_and_shows_an_image_as_text():
    assert shown_text.without_images("**Try this:**\n- breathe") == "**Try this:**\n- breathe"
    assert shown_text.without_images("![a](https://example.com/p.png)") == "!\\[a](https://example.com/p.png)"
    # A backslash before the mark would have cancelled an escape placed on the mark itself.
    assert shown_text.without_images("\\![a](https://example.com/p.png)") == "\\!\\[a](https://example.com/p.png)"


def test_a_message_is_shown_by_who_wrote_it():
    assert shown_text.shown({"role": "user", "content": "*hi*"}) == "\\*hi\\*"
    assert shown_text.shown({"role": "mani", "content": "*hi* ![a](b)"}) == "*hi* !\\[a](b)"
