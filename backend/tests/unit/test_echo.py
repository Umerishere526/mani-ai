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


async def test_no_rewrite_when_the_turn_has_no_full_attempt_left(monkeypatch):
    """Every wait on a turn stays under 90 s: a rewrite needs a whole attempt left of the turn's budget."""
    import uuid

    from mani.chat import runner
    from mani.chat.reply import Safety, TurnReply
    from mani.db import llm_calls
    from mani.llm import client
    from tests.routes import ROUTE

    asked = []

    async def complete(*args, **kwargs):
        asked.append(kwargs)

    monkeypatch.setattr(runner.client, "complete", complete)
    reply = TurnReply(route=ROUTE, text="You just want ten minutes to sit down before anyone needs anything.",
                      safety=Safety(level="none"), notes="n")
    call = client.Call(value=reply, model="m", usage=llm_calls.Usage(), latency_ms=1, call_id=uuid.uuid4())
    request = runner._Request(messages=[], schema=TurnReply, kwargs={}, version=(1, None))
    out = await runner._in_its_own_words(request, {}, call, THEIRS, True, spent=30.0)
    assert out is call and asked == []


def test_inside_a_set_a_paraphrase_starting_with_so_is_not_handed_back():
    """muhammad's targets paraphrase this way ("So you're treating…"); inside a set only a copied run counts
    (2026-11-23)."""
    theirs = ["i'm treating my position as evidence of my future"]
    paraphrase = "So you're treating your current position as evidence of your future potential."
    assert handed_back(paraphrase, theirs) is not None
    assert handed_back(paraphrase, theirs, framed=False) is None
    assert handed_back("You're treating my position as evidence of my future.", theirs, framed=False) is not None
