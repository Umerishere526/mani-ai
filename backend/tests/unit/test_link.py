# ABOUTME: Whether a link's earlier point is something the person said: plain code over their earlier messages.
# ABOUTME: Its answer is only recorded in the turn's trace; it never changes a reply.

from mani.chat.link import said_before


def test_a_point_they_made_earlier_is_found():
    assert said_before("staying late most days", ["I've been staying late almost every day", "my boss"])


def test_a_point_they_never_made_is_not_found():
    assert not said_before("her father left", ["work is a lot", "my boss never listens"])


def test_nothing_to_compare_is_not_found():
    assert not said_before("", ["anything at all"]) and not said_before("staying late", [])
