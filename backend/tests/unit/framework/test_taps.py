# ABOUTME: What a tapped button means for the turn: which framework starts, when the five steps are due, when an
# ABOUTME: offer is set aside, and what the reply is told; a tap on a stale button means nothing.

from tests.styled import load

tap_event = load("taps").tap_event
stages_of = load("framework").stages_of
from mani.llm.schema import SmartPrompt
from tests.unit.framework.frameworks import REGISTRY, offered


def test_start_starts_only_the_framework_on_the_offer_that_is_still_open():
    """Try it under the lead-in and Start after the five steps carry the id, so each starts only the open offer."""
    for label, phase in (("Start ABCDE", "steps"), ("Try it", "offering")):
        tap = SmartPrompt(label=label, technique="abcde")
        assert tap_event(tap, REGISTRY, offered("abcde", phase)).starting.id == "abcde"
        assert tap_event(tap, REGISTRY, None).starting is None
        assert tap_event(tap, REGISTRY, offered("thought_reframe")).starting is None


def test_start_tells_the_reply_the_first_stage_only():
    fact = tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, offered("abcde", "steps")).fact
    assert '"A is for Activating Event."' in fact and "B is for" not in fact and "go on to" not in fact
    assert "from the whole story to one moment" in fact


def test_tell_me_more_asks_the_reply_for_its_reason_and_leaves_the_steps_to_code():
    """The Master Threshold Conversation Appendix (2026-12-01): Tell me more explains the framework for this person."""
    event = tap_event(SmartPrompt(label="Tell me more"), REGISTRY, offered("abcde"))
    assert event.starting is None and not event.set_aside and "framework" in event.fact and "code adds" in event.fact
    assert tap_event(SmartPrompt(label="Tell me more"), REGISTRY, None).fact == 'They tapped the button "Tell me more".'


def test_keep_chatting_sets_the_offer_aside_and_never_declines_it():
    for phase in ("offering", "steps"):
        event = tap_event(SmartPrompt(label="Keep chatting", decline=True), REGISTRY, offered("abcde", phase))
        assert event.set_aside is True and event.starting is None and event.fact


def test_no_tap_means_nothing():
    event = tap_event(None, REGISTRY, offered("abcde"))
    assert (event.fact, event.starting, event.set_aside) == (None, None, False)


def test_a_frameworks_stages_are_its_phases_after_the_offer():
    assert stages_of(REGISTRY.get("abcde")) == ["activate", "belief", "consequence", "dispute", "effective"]
