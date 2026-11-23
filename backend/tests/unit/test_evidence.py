# ABOUTME: Whether what the planner keeps as their words is really in the message it names: plain code, no model.
# ABOUTME: An entry naming the wrong message, or text they never wrote, is not kept and leaves no id.

from mani.chat.evidence import found_in, kept
from mani.chat.plan import Said


def test_text_is_found_only_in_the_message_it_names():
    theirs = ["my boss never says good job", "I stay late most days"]
    assert found_in("staying late most days", theirs[1]) and not found_in("staying late most days", theirs[0])


def test_common_words_alone_are_not_found():
    assert not found_in("they have been really angry", "i have been really tired")


def test_an_entry_naming_the_wrong_message_is_not_kept():
    entries = [Said(message=1, text="stay late most days", restates=None)]
    assert kept(entries, ["my boss never says good job", "I stay late most days"], first_id=0)[0] == []


def test_an_entry_naming_no_message_of_theirs_is_not_kept():
    entries = [Said(message=3, text="stay late most days", restates=None)]
    assert kept(entries, ["hi", "I stay late most days"], first_id=0)[0] == []


def test_kept_entries_get_ids_in_order_and_dropped_ones_leave_no_id():
    entries = [Said(message=2, text="made up entirely", restates=None),
               Said(message=2, text="stay late most days", restates=None)]
    kept_entries, ids = kept(entries, ["hi", "I stay late most days"], first_id=4)
    assert kept_entries == [{"id": 4, "message": 2, "text": "stay late most days", "restates": None}]
    assert ids == {5: 4}
