# ABOUTME: What a tapped button means for the turn: which framework starts, when the explanation, the walk-through or
# ABOUTME: the example are due, when an offer is set aside, and what the reply is told; a stale button means nothing.

from mani.chat import facts
from mani.chat.taps import TapEvent, explain_fact, tap_event
from mani.chat.techniques import stages_of, steps_text
from mani.chat.turn import _event
from mani.llm.schema import SmartPrompt
from tests.unit.frameworks import REGISTRY, offered, running

ABCDE = REGISTRY.get("abcde")


def test_start_starts_only_the_framework_on_the_offer_that_is_still_open():
    """An old Try it button from before the client's sequence carries the id too, so it still starts the open offer."""
    for label in ("Start ABCDE", "Try it"):
        tap = SmartPrompt(label=label, technique="abcde")
        assert tap_event(tap, REGISTRY, offered("abcde", "steps")).starting.id == "abcde"
        assert tap_event(tap, REGISTRY, None).starting is None
        assert tap_event(tap, REGISTRY, offered("thought_reframe")).starting is None


def test_the_start_opens_the_first_stage_and_fills_nothing_in():
    """The set starts at its first stage, with its line (muhammad, 2026-11-23)."""
    fact = tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, offered("abcde", "steps")).fact
    assert "its first stage, `activate`" in fact and "already answered" not in fact


def test_show_me_how_names_each_step_by_its_title():
    fact = tap_event(SmartPrompt(label="Show me how"), REGISTRY, offered("abcde")).fact
    assert "A: Activating Event" in fact and "A is for" not in fact


def test_not_sure_asks_for_an_explanation():
    assert tap_event(SmartPrompt(label="Not sure"), REGISTRY, offered("abcde")).explain.id == "abcde"
    assert tap_event(SmartPrompt(label="Not sure"), REGISTRY, None).explain is None


def test_show_me_how_asks_for_a_walk_through_of_their_situation():
    """The client expected to be shown how to work through her own issue (2026-11-19)."""
    event = tap_event(SmartPrompt(label="Show me how"), REGISTRY, offered("abcde"))
    assert event.walk_through.id == "abcde" and event.explain is None and event.starting is None
    assert "ABCDE" in event.fact and "their own situation" in event.fact and "don't start the set" in event.fact


def test_give_me_a_tool_starts_the_open_offer():
    tool = tap_event(SmartPrompt(label="Give me a tool"), REGISTRY, offered("abcde"))
    start = tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, offered("abcde"))
    assert tool.starting.id == "abcde" and tool == start


def test_show_me_how_on_a_lapsed_offer_asks_for_nothing():
    for label in ("Show me how", "Give me a tool"):
        event = tap_event(SmartPrompt(label=label), REGISTRY, None)
        assert (event.walk_through, event.starting, event.explain) == (None, None, None), label
        assert event.fact == f'They tapped the button "{label}".'


def test_i_need_an_example_asks_for_the_worked_example():
    event = tap_event(SmartPrompt(label="I need an example"), REGISTRY, offered("abcde", "steps"))
    assert event.example.id == "abcde"


def test_the_example_is_written_for_a_situation_like_theirs():
    """The client, 2026-11-23: a boss and a sick child were shown to someone facing a holiday alone."""
    from mani.chat.taps import example_fact
    told = example_fact(REGISTRY.get("abcde"))
    assert "for someone in a situation like theirs" in told and "never their own answers" in told
    assert "A (what happened); B (the belief)" in told and "its start buttons follow your reply" in told
    assert "boss" not in told and "child" not in told
    assert "a different situation of the same kind" in told and "never their facts or their words" in told


def test_talk_more_first_sets_the_offer_aside_and_never_declines_it():
    event = tap_event(SmartPrompt(label="Talk more first"), REGISTRY, offered("abcde", "steps"))
    assert event.set_aside is True and event.starting is None and event.fact


def test_finish_for_now_after_the_questions_asks_for_a_goodbye():
    event = tap_event(SmartPrompt(label="Finish for Now"), REGISTRY, None)
    assert "ask nothing" in event.fact


def test_no_tap_means_nothing():
    event = tap_event(None, REGISTRY, offered("abcde"))
    assert (event.fact, event.starting, event.set_aside, event.explain, event.example) == (None, None, False, None, None)


def test_a_frameworks_stages_are_its_phases_after_the_offer():
    assert stages_of(REGISTRY.get("abcde")) == ["activate", "belief", "consequence", "dispute", "effective"]


def test_an_old_keep_chatting_button_sets_the_offer_aside():
    """The final review, 2026-11-18: a decline button stored before the client's sequence read as the closing Keep
    Chatting, and the person who said no got the five steps."""
    event = tap_event(SmartPrompt(label="Keep chatting", decline=True), REGISTRY, offered("abcde"))
    assert event.set_aside is True and event.explain is None


def test_not_sure_is_explained_for_them_from_the_clients_material():
    """The client, 2026-11-20: Not sure explains what it is, how its steps work and how it might help with their concern,
    rather than the same fixed text for everyone."""
    fact = explain_fact(ABCDE, "supportive")
    assert steps_text(ABCDE, "supportive") in fact and "never word for word" in fact and "Don't start it" in fact


def test_not_sure_while_held_asks_for_no_explanation():
    for overseer in (False, True):
        assert _event(TapEvent(explain=ABCDE), held=True, style="supportive", overseer=overseer) is None
        assert _event(TapEvent(explain=ABCDE), held=False, style="supportive", overseer=overseer) == explain_fact(
            ABCDE, "supportive")


def test_a_start_while_held_is_said_to_wait_to_the_overseer_alone():
    """Safety is the overseer's: the writer is told nothing of a turn held for it."""
    assert _event(TapEvent(starting=ABCDE), held=True, style="directive", overseer=True) == facts.HELD_START
    assert _event(TapEvent(starting=ABCDE), held=True, style="directive", overseer=False) is None


def test_show_me_how_puts_their_case_in_each_step_not_the_steps_names_alone():
    """Round 3, conversation 6: with each step's line quoted, the walk-through listed the five names and nothing of her."""
    for framework_id in ("abcde", "thought_reframe"):
        fact = tap_event(SmartPrompt(label="Show me how"), REGISTRY, offered(framework_id)).fact
        assert "what that step would be in their case" in fact and "never the step's name alone" in fact
        assert '"Step 1 is' not in fact and '"A is for' not in fact


def test_show_me_how_never_invents_a_detail():
    """The client, 2026-11-20: Show me how uses what they shared, without inventing details."""
    fact = tap_event(SmartPrompt(label="Show me how"), REGISTRY, offered("abcde")).fact
    assert "Never add a detail they didn't give" in fact
    reframe = tap_event(SmartPrompt(label="Show me how"), REGISTRY, offered("thought_reframe")).fact
    assert "A, B, C, D and E" not in reframe and "Never add a detail they didn't give" in reframe


def test_a_tap_that_starts_the_set_says_to_begin_and_not_to_talk_about_the_button():
    """A live chat, 2026-11-23: Give me a tool was answered with "These questions are the tool"."""
    fact = tap_event(SmartPrompt(label="Give me a tool"), REGISTRY, offered("abcde")).fact
    assert "Begin at once" in fact and "say nothing about the button, the tool or the set itself" in fact


def test_yes_and_no_after_the_practical_question_say_what_they_want_and_otherwise_mean_nothing_special():
    at = running("abcde", "practical_check")
    yes = tap_event(SmartPrompt(label="Yes"), REGISTRY, None, running=at)
    no = tap_event(SmartPrompt(label="No"), REGISTRY, None, running=at)
    assert yes.practical is True and "one idea" in yes.fact and "finish" not in yes.fact
    assert no.practical is False and "ask nothing" in no.fact and "set action to finish" in no.fact
    elsewhere = tap_event(SmartPrompt(label="Yes"), REGISTRY, None, running=running("abcde", "belief"))
    assert elsewhere.practical is None


def test_a_held_turn_gets_no_practical_idea_for_a_yes():
    at = running("abcde", "practical_check")
    yes = tap_event(SmartPrompt(label="Yes"), REGISTRY, None, running=at)
    for overseer in (False, True):
        assert _event(yes, held=False, style="reflective", overseer=overseer) == yes.fact
        assert _event(yes, held=True, style="reflective", overseer=overseer) is None
