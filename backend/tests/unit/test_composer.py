# ABOUTME: Checks what a turn's system prompt says about the person, the sections a prompt file is read by, that the
# ABOUTME: style files' examples are hers and few, and that the model, effort and hosts come from the prompt row.

import pathlib
import re
import time
import uuid

import pytest

from mani.chat.enforce import banned_phrases, forbidden_words
from mani.chat.techniques import Registry
from mani.config import get_settings
from mani.errors import ServiceError
from mani.models.rows import Profile, Prompt, TechniqueTried, ThreadSummary
from mani.prompts import composer
from mani.prompts.cache import Config
from scripts.seed import PROMPTS_DIR, parse_prompt

USER = uuid.UUID("a0000000-0000-4000-8000-00000000000a")
THREAD = uuid.UUID("b0000000-0000-4000-8000-00000000000b")


def config(*prompts: Prompt) -> Config:
    return Config(prompts={p.name: p for p in prompts}, registry=Registry([]), loaded_at=time.monotonic())


def test_onboarding_answers_reach_the_prompt_but_the_style_does_not():
    """The style is resolved per turn from the conversation first, so the profile's answer is left out here rather
    than contradicting a conversation that chose differently."""
    said = composer.user_context(
        Profile(user_id=USER, nickname="Al", topics=["burnout", "boundaries"], support_style="directive"))
    assert '"Al"' in said and "burnout, boundaries" in said
    assert "directive" not in said.lower()
    assert composer.user_context(Profile(user_id=USER)) is None
    assert composer.user_context(None) is None


def test_the_summary_carries_what_was_tried_and_whether_it_helped():
    summary = composer.summary_layer(ThreadSummary(
        thread_id=THREAD, user_id=USER, summary="Talked about work.",
        techniques_tried=[TechniqueTried(name="abcde", helpful=True)],
    ))
    assert "Talked about work." in summary and "abcde (helpful)" in summary
    assert composer.summary_layer(None) is None


def test_the_model_effort_and_hosts_come_from_the_prompt_row():
    routing = {"only": ["fireworks"], "zdr": True}
    row = Prompt(id=uuid.uuid4(), name="mani", content="MANI", model_id="minimax/minimax-m3.1-flash",
                 model_parameters={"reasoning_effort": "low"}, routing=routing)
    assert composer.model_settings(config(row), "mani") == (
        "minimax/minimax-m3.1-flash", {"reasoning_effort": "low"}, routing)
    unnamed = row.model_copy(update={"model_id": None})
    assert composer.model_settings(config(unnamed), "mani")[0] == get_settings().default_chat_model


def test_a_missing_prompt_row_is_refused_not_skipped():
    """Deactivating the row in the portal must fail the turn, not quietly change Mani."""
    with pytest.raises(ServiceError):
        composer.model_settings(config(), "mani")


def test_a_section_is_the_text_under_its_heading_and_nothing_when_it_is_absent():
    content = "# Your style\nIntro.\n\n## understand\nHear them.\n\n## practical\nSteps.\n"
    assert composer.preamble(content) == "# Your style\nIntro."
    assert composer.section(content, "understand") == "Hear them."
    assert composer.section(content, "practical") == "Steps."
    assert composer.section(content, "offer") == ""


STYLES = ("directive", "reflective", "supportive")
SECTIONS = ("understand", "offer", "abcde", "practical", "takeaway", "conclusion", "safety")
NOT_FOR_REUSE = "These show the behaviour, never lines to reuse."
HERS = pathlib.Path(__file__).resolve().parents[3] / "docs/client/attachments/2026-12-01-threshold-standard"
CONVERSATIONS = ("mani-threshold-workplace-chat.txt", "mani-personal-threshold-chat.txt",
                 "mani-safety-threshold-chats.txt")
# Where each style's conversation starts in her three documents.
STARTS = re.compile(r"^(Directive|Reflective|Supportive) (?:Style|Safety Conversation)$", re.MULTILINE)
# One of her Workplace practical options, word for word: the anti-copying rule allows them in one style file only.
WORKPLACE_OPTION = "I can prioritize this. Which of my other assignments should I postpone?"


def flat(text: str) -> str:
    """Her text with page numbers, speaker labels and line wraps taken out, so a reply reads as one line."""
    lines = [line.strip() for line in text.splitlines() if line.strip() and not line.strip().isdigit()]
    joined = ""
    for line in lines:
        line = re.sub(r"^(MANI|USER|User):\s*", "", line)
        joined += line if joined.endswith("-") else f" {line}"
    return " ".join(joined.split())


def her_conversations() -> dict[str, str]:
    """Each style's three conversations (Workplace, Personal, Safety) as one flat text."""
    by_style = dict.fromkeys(STYLES, "")
    for name in CONVERSATIONS:
        parts = STARTS.split((HERS / name).read_text())
        for style, text in zip(parts[1::2], parts[2::2]):
            by_style[style.lower()] += flat(text)
    return by_style


def exchanges(section: str) -> list[tuple[str, str]]:
    """The section's examples as (their line, MANI's reply) pairs."""
    lines = [line for line in section.splitlines() if line.startswith(("They: ", "MANI: "))]
    assert [line.split(":")[0] for line in lines] == ["They", "MANI"] * (len(lines) // 2), "one line each, in turn"
    return [(they[len("They: "):], mani[len("MANI: "):]) for they, mani in zip(lines[::2], lines[1::2])]


@pytest.mark.parametrize("style", STYLES)
def test_each_style_file_holds_two_or_three_of_her_exchanges_per_phase_from_its_own_conversations(style):
    """Her examples are the standard, and the model copies examples (journal, 2026-10-29): single exchanges, a few,
    marked as never for reuse, and only from her conversation in that style."""
    content = parse_prompt(PROMPTS_DIR / f"style_{style}.md")["content"]
    hers = her_conversations()[style]
    for name in SECTIONS:
        section = composer.section(content, name)
        assert section.startswith(NOT_FOR_REUSE), name
        pairs = exchanges(section)
        # Her conversations hold one takeaway reply each: the reply to what they found most helpful. The framework
        # may hold a fourth: her smaller belief after a doubt at E (muhammad, 2026-12-10).
        assert (1 if name == "takeaway" else 2) <= len(pairs) <= (4 if name == "abcde" else 3), name
        for they, mani in pairs:
            assert flat(they) in hers and flat(mani) in hers, (name, mani[:60])
            assert forbidden_words(mani) == [] and banned_phrases(mani) == [], (name, mani[:60])


# How long a reply runs, from her replies: about 40 words against the live test's 101 (topics rating, fault 1).
LENGTH = ("Length: most replies are two to four sentences and one question. The practical options reply and the "
          "conclusion may be longer. Never a second paragraph that explains the first.")
LONGEST_EXAMPLE = 70


@pytest.mark.parametrize("style", STYLES)
def test_each_style_says_how_long_a_reply_runs_and_shows_no_example_longer(style):
    content = parse_prompt(PROMPTS_DIR / f"style_{style}.md")["content"]
    assert LENGTH in composer.preamble(content)
    for name in SECTIONS:
        for _they, mani in exchanges(composer.section(content, name)):
            # Her Directive options reply is the one longer reply shown: the practical options reply may run longer.
            assert len(mani.split()) <= LONGEST_EXAMPLE or WORKPLACE_OPTION in mani, (name, mani[:60])


def test_her_workplace_options_word_for_word_are_in_one_style_file_at_most():
    files = {style: parse_prompt(PROMPTS_DIR / f"style_{style}.md")["content"] for style in STYLES}
    holding = [style for style, content in files.items() if WORKPLACE_OPTION in content]
    assert len(holding) <= 1


def test_directive_shows_her_options_reply_and_her_reply_that_turns_back():
    """Her options reply is the one example of options to choose from; her reply to "i feel upset that i am always
    comparing myself" is the one example of turning back to what is unresolved."""
    content = parse_prompt(PROMPTS_DIR / "style_directive.md")["content"]
    assert WORKPLACE_OPTION in composer.section(content, "practical")
    assert "When did you first start feeling that you didn't measure up?" in composer.section(content, "abcde")


def test_every_style_acknowledges_with_something_of_its_own_understands_before_it_questions_and_sets_out_approaches():
    """manasa's tests of the 2026-12-03 build (restating, a conclusion questioned too early, one script) and
    muhammad's ruling of 2026-12-04: the fixes are about quality, so they are rules for every style, in the shared
    prompts; each style delivers them its own way. Lolly's conversations do all three in all three styles."""
    core = parse_prompt(PROMPTS_DIR / "mani.md")["content"]
    phases = parse_prompt(PROMPTS_DIR / "phases.md")["content"]
    understand, practical = composer.section(phases, "understand"), composer.section(phases, "practical")
    assert "on the one thing that matters most in what they just said, never their message said back" in core
    assert "Leave it empty whenever your question" in core and "acknowledg" not in understand.split("\n- ")[0]
    assert "Never question a conclusion they drew until you understand what is behind it" in core
    assert "set out two or three different approaches together in one reply, before they ask for more than one" in practical
    assert "steps one at a time" in practical and "A habit, or how they see themselves" in practical
    for style in STYLES:
        own = composer.preamble(parse_prompt(PROMPTS_DIR / f"style_{style}.md")["content"])
        assert "A reply may be the question alone." not in own, "no style carries a rule of its own for these"
    # Supportive's line is always shown (reply.ALWAYS_ACKNOWLEDGED_STYLE). A chat of 2026-12-11 showed two lines that
    # only said her facts back and two that the text then repeated.
    supportive = composer.preamble(parse_prompt(PROMPTS_DIR / "style_supportive.md")["content"])
    assert "It is never only the facts they just told you, said back" in supportive
    assert "Your text goes on from it and never says the same thing again" in supportive


def test_when_a_safety_question_is_asked_and_how_follows_her_v2_protocol():
    """The client's V2 safety protocol, Decision 2 and Part Two 17, after her test of 2026-12-04 ("Our chat is out of
    control": "i am done" about a business partner was asked about ending her life): no question because a word
    appears, none when the conversation already says what they mean, a question about what they are referring to
    when it is genuinely unclear, and her direct question when warning signs build up."""
    core = parse_prompt(PROMPTS_DIR / "mani.md")["content"]
    for said in ("because a particular word appears", "already says what they mean, never ask",
                 "When you say you can't do this anymore, what are you referring to?",
                 "When you say you feel there is no way out, are you having thoughts of ending your life?",
                 "have not said the word suicide"):
        assert said in core, said
    for sign in ("no reason to live", "no way out", "better off without them", "disappear or die", "giving up",
                 "unbearable", "death or dying", "nothing will ever improve", "no alternatives"):
        assert sign in core, sign
    for feeling in ("Loneliness", "sadness", "frustration", "disappointment", "grief", "exhaustion"):
        assert feeling in core, feeling


def test_the_offer_names_the_belief_or_pattern_it_would_examine():
    """Two Reflective test chats (2026-12-06): the offer said ABCDE could help "explore those concerns" and "the
    choices you see". Every offer in her threshold chats first names the pattern ("Feeling disappointed with your
    circumstances and believing you're inadequate may be two different things")."""
    phases = parse_prompt(PROMPTS_DIR / "phases.md")["content"]
    understand = composer.section(phases, "understand")
    assert "your style may first name the pattern" not in understand
    assert "name, once and in one sentence, the central belief their words show" in understand
    # Manasa, 2026-12-15: the invitation "summarizes several previous statements at considerable length"; concise,
    # on the central belief and how the framework could help, with an observation only when appropriate.
    assert "never a summary of what they told you or every worry they mentioned" in understand
    assert "how it would help them with that belief, and where it could start" in understand
    assert "An observation comes first only when it helps them see something they may have overlooked." in understand


def test_a_worry_added_once_stakes_and_effect_are_heard_is_taken_in_not_opened():
    """A Directive chat (2026-12-08): a fifth question about what they fear, on a worry whose cause they had told,
    drew "dont u already know it?". Nothing they told is asked for again, and no item is owed a question."""
    understand = composer.section(parse_prompt(PROMPTS_DIR / "phases.md")["content"], "understand")
    assert "what they already told you is never asked for again" in understand
    assert "the next question is what they want" not in understand
    assert "asked about only when you cannot tell what they want without it" in understand


def test_directive_never_says_i_m_sorry_and_the_shared_rule_leaves_room_for_that():
    """muhammad, 2026-12-08, after a Directive chat on main apologised six times: in Directive the phrase is not
    used, for a mistake or in sympathy. The shared rule on being corrected must not allow what the style rules out."""
    core = parse_prompt(PROMPTS_DIR / "mani.md")["content"]
    directive = composer.preamble(parse_prompt(PROMPTS_DIR / "style_directive.md")["content"])
    assert 'Directive never says "I\'m sorry"' in directive
    assert "is fine" not in directive.split('Directive never says "I\'m sorry"')[1]
    assert "unless your style rules the apology out" in core


def test_a_question_never_reads_as_if_mani_forgot_and_a_thin_message_gets_no_filler():
    """muhammad, 2026-12-08: a general question their earlier answer covers "makes it look like MANI has forgotten
    things"; "for you" was asked of a concern she held for the company; and "We can take this one thing at a time"
    is filler."""
    core = parse_prompt(PROMPTS_DIR / "mani.md")["content"]
    assert "say what you know of it and ask for the one new thing by name" in core
    assert "never word it as if it were about them" in core
    assert "never a line about how the conversation will go or what you will do together" in core
