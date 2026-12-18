# ABOUTME: What a tapped button or one of her labels typed whole means for the turn: which framework starts, when her
# ABOUTME: explanation is due, when an offer is set aside, and what the reply is told; a stale button means nothing.

from mani.chat.taps import find_tapped_prompt, tap_event
from mani.chat.techniques import stages_of
from mani.llm.schema import SmartPrompt
from mani.models.rows import Message, MessageRole
from tests.unit.frameworks import REGISTRY, THREAD, offered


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


def test_an_offer_button_with_no_offer_to_answer_means_nothing():
    """Typed with no offer open or set aside, her offer labels are a plain message: the reply is told of no tap."""
    for label in ("Try it", "Tell me more", "Keep chatting", "Start ABCDE"):
        event = tap_event(SmartPrompt(label=label), REGISTRY, None)
        assert (event.fact, event.explain, event.starting, event.set_aside) == (None, None, None, False), label


def test_her_labels_typed_whole_are_read_in_any_case_and_with_end_punctuation():
    """Spec 5.3 and 8: the whole message, trimmed of spaces and end punctuation, equal to one of her labels."""
    for typed, label in (("try it.", "Try it"), ("  TELL ME MORE!! ", "Tell me more"),
                         ("keep chatting", "Keep chatting"), ("start abcde?", "Start ABCDE"), ("Try it", "Try it")):
        assert find_tapped_prompt([], typed, REGISTRY).label == label, typed
    for other in ("let's try it now", "try", "", "Start DBT STOP", "Feel better"):
        assert find_tapped_prompt([], other, REGISTRY) is None, other


def message(role: MessageRole, content: str, prompt_options: list[dict] | None = None) -> Message:
    return Message(id=THREAD, thread_id=THREAD, user_id=THREAD, role=role, content=content,
                   prompt_options=prompt_options, created_at="2026-12-01T00:00:00Z")


def test_a_typed_label_is_a_tap_whatever_buttons_the_last_reply_carried():
    """Live test: "Start ABCDE" typed after Keep chatting did nothing, because no Start button was showing."""
    history = [message(MessageRole.USER, "keep chatting"), message(MessageRole.MANI, "Sure.")]
    start = find_tapped_prompt(history, "start ABCDE.", REGISTRY)
    assert start.label == "Start ABCDE" and start.technique == "abcde"
    assert find_tapped_prompt(history, "Keep chatting!", REGISTRY).decline is True
    assert find_tapped_prompt(history, "try it", REGISTRY).label == "Try it"
    assert find_tapped_prompt(history, "let's try it now", REGISTRY) is None
    shown = [message(MessageRole.MANI, "How do you feel?", [{"label": "Feel better"}])]
    assert find_tapped_prompt(shown, "feel better", REGISTRY).label == "Feel better"


def test_a_typed_label_answers_an_offer_that_was_set_aside_as_it_would_an_open_one():
    """The row of an offer moved past (phase null) is answered like an open one: Try it and Start start it, Tell me
    more explains it, and Keep chatting keeps it aside."""
    aside = offered("abcde", None)
    assert tap_event(SmartPrompt(label="Try it"), REGISTRY, aside).starting.id == "abcde"
    assert tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, aside).starting.id == "abcde"
    assert tap_event(SmartPrompt(label="Tell me more"), REGISTRY, aside).explain.id == "abcde"
    assert tap_event(SmartPrompt(label="Keep chatting", decline=True), REGISTRY, aside).set_aside is True


def test_a_retired_label_is_a_plain_message_and_a_current_one_names_its_button():
    """The final review: a tap on an old "Show me how" was told to the reply as a button tap."""
    for label in ("Show me how", "Give me a tool", "Not sure", "Talk more first"):
        event = tap_event(SmartPrompt(label=label), REGISTRY, offered("abcde"))
        assert (event.fact, event.starting, event.explain, event.set_aside) == (None, None, None, False), label
    assert tap_event(SmartPrompt(label="Feel better"), REGISTRY, None).fact == 'They tapped the button "Feel better".'


def test_tell_me_more_typed_under_her_explanation_is_answered_rather_than_sent_again():
    """Her explanation is never sent twice: under it, "tell me more" is a question the reply answers."""
    event = tap_event(SmartPrompt(label="Tell me more"), REGISTRY, offered("abcde", "steps"))
    assert (event.fact, event.explain, event.starting, event.set_aside) == (None, None, None, False)


def test_keep_chatting_sets_the_offer_aside_and_never_declines_it():
    for phase in ("offering", "steps"):
        event = tap_event(SmartPrompt(label="Keep chatting", decline=True), REGISTRY, offered("abcde", phase))
        assert event.set_aside is True and event.starting is None and event.explain is None and event.fact


def test_no_tap_means_nothing():
    event = tap_event(None, REGISTRY, offered("abcde"))
    assert (event.fact, event.starting, event.set_aside, event.explain) == (None, None, False, None)


def test_a_frameworks_stages_are_its_phases_after_the_offer():
    assert stages_of(REGISTRY.get("abcde")) == ["activate", "belief", "consequence", "dispute", "effective"]
