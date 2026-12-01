# ABOUTME: What a tapped button means for the turn: which framework starts, when her explanation is due,
# ABOUTME: when an offer is set aside, and what the reply is told; a stale button means nothing.

from mani.chat.taps import tap_event
from mani.chat.techniques import stages_of
from mani.llm.schema import SmartPrompt
from tests.unit.frameworks import REGISTRY, offered


def test_start_starts_only_the_framework_on_the_offer_that_is_still_open():
    """Start ABCDE and a Try it that carries the id both start the open offer."""
    for label in ("Start ABCDE", "Try it"):
        tap = SmartPrompt(label=label, technique="abcde")
        assert tap_event(tap, REGISTRY, offered("abcde", "steps")).starting.id == "abcde"
        assert tap_event(tap, REGISTRY, None).starting is None
        assert tap_event(tap, REGISTRY, offered("thought_reframe")).starting is None


def test_start_tells_the_reply_the_first_stage_only():
    fact = tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, offered("abcde", "steps")).fact
    assert '"A is for Activating Event."' in fact and "B is for" not in fact and "go on to" not in fact
    assert "what they already told you for that stage" in fact and "one moment" not in fact


def test_try_it_starts_the_offered_set_and_tell_me_more_explains_it():
    tried = tap_event(SmartPrompt(label="Try it"), REGISTRY, offered("abcde"))
    assert tried.starting.id == "abcde" and tried.explain is None
    assert '"A is for Activating Event."' in tried.fact and "B is for" not in tried.fact
    more = tap_event(SmartPrompt(label="Tell me more"), REGISTRY, offered("abcde"))
    assert more.explain.id == "abcde" and more.starting is None


def test_an_offer_button_with_no_offer_open_means_nothing_to_the_offer():
    for label in ("Try it", "Tell me more"):
        event = tap_event(SmartPrompt(label=label), REGISTRY, None)
        assert (event.explain, event.starting, event.set_aside) == (None, None, False), label


def test_a_retired_label_is_a_plain_message_and_a_current_one_names_its_button():
    """The final review: a tap on an old "Show me how" was told to the reply as a button tap."""
    for label in ("Show me how", "Give me a tool", "Not sure", "Talk more first"):
        event = tap_event(SmartPrompt(label=label), REGISTRY, offered("abcde"))
        assert (event.fact, event.starting, event.explain, event.set_aside) == (None, None, None, False), label
    assert tap_event(SmartPrompt(label="Feel better"), REGISTRY, None).fact == 'They tapped the button "Feel better".'


def test_keep_chatting_sets_the_offer_aside_and_never_declines_it():
    for phase in ("offering", "steps"):
        event = tap_event(SmartPrompt(label="Keep chatting", decline=True), REGISTRY, offered("abcde", phase))
        assert event.set_aside is True and event.starting is None and event.explain is None and event.fact


def test_no_tap_means_nothing():
    event = tap_event(None, REGISTRY, offered("abcde"))
    assert (event.fact, event.starting, event.set_aside, event.explain) == (None, None, False, None)


def test_a_frameworks_stages_are_its_phases_after_the_offer():
    assert stages_of(REGISTRY.get("abcde")) == ["activate", "belief", "consequence", "dispute", "effective"]
