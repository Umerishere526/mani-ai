# ABOUTME: Whether a reply hands the person's own words back: a copied run of their words, a "So…" or an
# ABOUTME: "it's not X, it's Y" built on them. Plain text in, the copied words out; no model.

from mani.chat.echo import handed_back

THEIRS = ["honestly I'm wrecked. I just want ten minutes to sit down before anyone needs anything from me",
          "it's not even really about the roundabout though",
          "it's what he saw that gets me"]


def test_a_copied_run_of_six_words_is_found():
    copied = handed_back("You just want ten minutes to sit down first. That makes sense.", THEIRS)
    assert copied is not None and "want ten minutes to sit down" in copied


def test_five_copied_words_are_not_enough():
    assert handed_back("Wanting ten minutes to sit is fair after a day like that.", THEIRS) is None


def test_so_built_on_their_words_is_found():
    """Round 2, conversation 4: "So it's less the roundabout and more what it seems to say about you"."""
    copied = handed_back("So it's less about the roundabout and more about you.", THEIRS)
    assert copied is not None and "about the roundabout" in copied


def test_its_not_x_its_y_built_on_their_words_is_found():
    assert handed_back("It's not the drawing, it's what he saw.", THEIRS) is not None


def test_a_reply_in_its_own_words_passes():
    assert handed_back("That sounds exhausting, coming home with nothing left to give.", THEIRS) is None
    assert handed_back("So, how have the evenings been this week?", THEIRS) is None


def test_curly_apostrophes_match():
    assert handed_back("It’s not the drawing, it’s what he saw.", THEIRS) is not None
