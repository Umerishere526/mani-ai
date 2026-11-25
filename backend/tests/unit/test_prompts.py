# ABOUTME: What each style's prompt file and the overseer's must hold for the code they work with: safety only in the
# ABOUTME: overseer's, the draft's and the review's fields, examples that join, one host. Read from the files, no model.

import re
from pathlib import Path
from typing import get_args

from mani.chat.pipeline import NOTE_HEADING
from mani.chat.reply import Checks, Reading, Rejected, Review, Underneath
from scripts.seed import FRAMEWORKS_DIR, PROMPTS_DIR, parse_prompt

STYLES = ("directive", "supportive", "reflective")
PROMPTS = {style: parse_prompt(PROMPTS_DIR / f"mani-{style}.md") for style in STYLES}
MANI = PROMPTS["directive"]["content"]
FIXTURES = Path(__file__).parent.parent / "fixtures"


def section(text: str, heading: str) -> str:
    """The text from `heading` to the next line that starts a top-level heading."""
    start = text.index(heading)
    end = text.find("\n# ", start + len(heading))
    return text[start:end if end != -1 else len(text)].strip()


def test_no_writer_prompt_mentions_safety_fields_or_the_route_situation():
    """The overseer owns safety and the rejected readings, and the route keeps only what they came for."""
    for style, prompt in PROMPTS.items():
        content = prompt["content"]
        for gone in ("# Safety", "`safety`", "### safety", "`rejected`", "### rejected", "`situation`", "`wants`",
                     "`on_now`", "safety worry", "safety concern", "safety question"):
            assert gone not in content, (style, gone)
        assert "another part of Mani handles safety" in content, style
        assert f'headed "{NOTE_HEADING}"' in content, style


SPEECH = re.compile(r'^(User|MANI)[^:\n]*: "(.*?)"$', re.MULTILINE | re.DOTALL)
PLAIN_WORDS = frozenset("a an and the of to in on at for it is i you he she we they my your his her him me that this "
                        "when what was be do does don't".split())


def words(speech: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", speech.lower())


def details_handed_back(reply: str, said: list[str]) -> int:
    """How many separate runs of two or more of their words, not all plain ones, the reply takes from what they said."""
    theirs = {pair for line in said for pair in zip(words(line), words(line)[1:])}
    mine = words(reply)
    runs, run = 0, []
    for pair in [*zip(mine, mine[1:]), None]:
        if pair in theirs:
            run.append(pair)
            continue
        runs += any(word not in PLAIN_WORDS for found in run for word in found)
        run = []
    return runs


def test_each_writer_prompt_has_an_example_that_joins_two_things_they_said():
    """The examples used to say one thing back, and the model copies examples: each style shows a reply that hands
    back two details from what the person said earlier in the same example."""
    for style, prompt in PROMPTS.items():
        examples = prompt["content"].split("<!-- joins -->")[1:]
        assert examples, style
        for example in examples:
            said, joined = [], False
            for speaker, speech in SPEECH.findall(example.split("\n# ")[0].split("\n## ")[0]):
                if speaker == "User":
                    said.append(speech)
                elif details_handed_back(speech, said) >= 2:
                    joined = True
            assert joined, (style, example[:200])


def test_every_style_describes_the_draft_s_fields():
    for prompt in PROMPTS.values():
        for field in ("came_for", "came_for_when", "options", "feelings"):
            assert f"`{field}`" in prompt["content"] or f"### {field}" in prompt["content"], field


def test_every_style_says_the_anchors_and_never_skips_a_stage():
    """muhammad, 2026-11-23."""
    for prompt in PROMPTS.values():
        assert "say its line" in prompt["content"] and "Never skip a stage" in prompt["content"]


def test_each_style_opens_with_the_client_s_definition_of_it():
    assert "Directive style: clear, concise, and focused" in PROMPTS["directive"]["content"]
    assert "Supportive style: warm, understanding, and encouraging" in PROMPTS["supportive"]["content"]
    assert "Reflective style: thoughtful, curious, and exploratory" in PROMPTS["reflective"]["content"]


def test_every_style_suggests_and_none_forbids_solutions_in_the_chat():
    """muhammad, 2026-11-23: suggestions in every style."""
    for style in ("supportive", "reflective"):
        assert "Suggest, in every style." in PROMPTS[style]["content"]
        assert "words they could use with someone, as an option they can change" in PROMPTS[style]["content"]
    assert "Offer one realistic starting point based on the actual situation." in DIRECTIVE
    for prompt in PROMPTS.values():
        assert "You never give solutions in the chat" not in prompt["content"]


def test_directive_works_out_a_next_step_before_how_they_feel():
    assert "Identify one practical next step." in MANI and "Work out the step together." in MANI
    for style in ("supportive", "reflective"):
        assert "Stronger, More focused and Still a bit tired" in PROMPTS[style]["content"]


def test_the_chat_tries_crusoe_first_and_deepinfra_only_when_it_fails():
    """Live runs of 2026-11-23: 9 conversations went to Crusoe and 2 to Together, which were sent about 2,000 fewer
    tokens, so runs of the same opening differed by host (muhammad: one host, 2026-11-23)."""
    for prompt in PROMPTS.values():
        routing = prompt["routing"]
        assert routing["only"] == routing["order"] == ["crusoe", "deepinfra"] and routing["allow_fallbacks"] is False


DIRECTIVE = PROMPTS["directive"]["content"]
SUPPORTIVE = PROMPTS["supportive"]["content"]
REFLECTIVE = PROMPTS["reflective"]["content"]


def test_the_formula_that_opened_every_reply_of_the_live_chat_is_gone_from_both_files():
    """The files taught "I'd like to understand…" as a rule and an example, and the model used it in every reply."""
    for text in (SUPPORTIVE, REFLECTIVE):
        assert "I'd like to understand" not in text and "what you'd like to understand" not in text


def test_a_possibility_question_is_about_meaning_and_never_ranks_feelings():
    for text in (SUPPORTIVE, REFLECTIVE):
        assert "what do you feel most strongly" not in text and "what do you feel first" not in text
        assert "Never ask which feeling hurt most, hardest or most strongly" in text


def test_the_lead_in_ties_to_what_they_said_and_asks_whether_to_go_through_it_together():
    """Lolly, 2026-11-23: "how could you test it" confused her, and the live chat's person said "test it how?"."""
    for text in (SUPPORTIVE, REFLECTIVE):
        assert "ask whether they would like to go through it together" in text
        assert 'Never ask "how could you test it"' in text
        assert "How might you test that belief" not in text and "How could you test that thought" not in text


def test_both_files_carry_the_rules_the_live_chat_broke():
    for text in (SUPPORTIVE, REFLECTIVE):
        for rule in ("Answer all of their latest message", "never assume who someone is",
                     "Never turn to the other person's side", "Never mark what they say",
                     "could be said to anyone", "Write American spelling",
                     "no writing task", "Not before you understand what happened"):
            assert rule in text, rule


# The rules for reading the person and for D, from the videos (the spec of 2026-11-24, sections 5 and 6).
WRITER_RULES = ("never follow it with a yes-or-no question", "Their reasons stay as they gave them",
                "Never ask about an idea or a stance", "ask the same thing again in plain words",
                "At D, ask about the proof", "When D shows the belief is borne out",
                "an idea waits until you have said back what they are going through",
                "starts from something they have said already works for them",
                "When they say they have to go while the set is running")


def test_every_writer_carries_the_reading_and_proof_rules():
    for name in STYLES:
        for rule in WRITER_RULES:
            assert rule in PROMPTS[name]["content"], (name, rule)
    for name in ("supportive", "reflective"):
        assert "keep the strongest words they used" in PROMPTS[name]["content"], name


def test_no_writer_prompt_asks_the_writer_to_confirm_the_core():
    """Code keeps the reading of what is underneath and hands it to the writer, so the writer neither marks nor
    confirms it."""
    for name in STYLES:
        assert "core_confirmed" not in PROMPTS[name]["content"] and "`core`" not in PROMPTS[name]["content"], name
    assert "Is that it?" not in PROMPTS["directive"]["content"]


def test_no_writer_prompt_or_framework_holds_imran():
    """The scenario of muhammad's test chat stays out of everything the model reads, or the model copies it."""
    texts = {style: prompt["content"] for style, prompt in PROMPTS.items()}
    texts["abcde"] = (FRAMEWORKS_DIR / "abcde.md").read_text()
    for name, text in texts.items():
        for word in ("work late", "disturb them", "drifted apart", "want to bother"):
            assert word not in text.lower(), (name, word)


def test_supportive_and_reflective_differ_in_nature():
    """The two were the same text but for one paragraph (found 2026-11-23); each now has its own section."""
    assert "Acknowledge what they are going through once" in SUPPORTIVE and "Acknowledge what they are going through once" not in REFLECTIVE
    assert "The finding is theirs" in REFLECTIVE and "The finding is theirs" not in SUPPORTIVE
    assert "offer a perspective gently" in SUPPORTIVE and "never as an explanation of them" in REFLECTIVE


def test_no_example_shows_what_a_rule_of_the_same_file_forbids():
    """Opus's review, 2026-11-23: the Reflective example drew a conclusion its own rule forbade, and the model copies
    examples."""
    for text in (SUPPORTIVE, REFLECTIVE):
        for line in ("Being a good sister doesn't mean saying yes every time. You can care about her and still have limits.",
                     "Her needing help is one thing.", "That's understandable.", "running on empty",
                     "pulled in different directions", "Thank you for telling me", "as long as you need"):
            assert line not in text.replace("Being a good sister doesn't mean saying yes every time. What happens", ""), line
        assert "you want some time back" in text or "what you want is some time back" in text


def test_directive_carries_the_same_repairs_as_the_other_two_files():
    """The rules the live chats broke, in muhammad's Directive file (2026-11-23), in its own words."""
    text = DIRECTIVE
    assert "I'd like to understand" not in text and "what you'd like to understand" not in text
    assert "Would you like to work through a few questions?" in text and 'Never ask "how could you test it"' in text
    for rule in ("Never assume someone's gender or relationship", "Never assume another person's intentions or motives",
                 "Do not use generic stock phrases", "Use everyday American English", "no writing task",
                 "Understand before advising", 'Avoid:\n"What does this say about you?"'):
        assert rule in text, rule

def test_reflective_gives_an_insight_at_the_right_moment_as_a_reading_and_none_of_its_examples_states_one_as_fact():
    """muhammad, 2026-11-23: the live Reflective chat explained her in every reply; the examples stated readings as facts."""
    reflective = PROMPTS["reflective"]["content"]
    assert "give an insight only when the moment is right" in reflective
    assert "Each reply gives them something they did not say themselves" not in reflective
    for stated_as_fact in ("It doesn't prove he wants you out", "tell me this isn't new", "You can't hold up both sides alone"):
        assert stated_as_fact not in reflective


def test_every_style_asks_for_possible_answers_as_buttons_and_never_says_the_set_to_them():
    for style, prompt in PROMPTS.items():
        content = prompt["content"]
        assert ("up to three short possible answers" in content), style
        assert 'Never say "set", "stage" or "framework" to them' in content
    assert "on a chat reply that asks a question, up to three short possible answers" in PROMPTS["reflective"]["content"]


def test_a_stage_the_chat_already_answers_is_not_dug_into_in_any_style():
    for style in ("supportive", "reflective"):
        assert "ask nothing more about it" in PROMPTS[style]["content"]
    assert "Ask only for information that is missing." in DIRECTIVE and "Never make the person repeat their story." in DIRECTIVE
    for prompt in PROMPTS.values():
        assert "ask what that sadness is like" not in prompt["content"]


def test_supportive_and_reflective_end_with_yes_and_no_for_one_practical_thing_and_directive_does_not():
    for style in ("supportive", "reflective"):
        assert "The app shows Yes and No" in PROMPTS[style]["content"]
    assert "The app shows Yes and No" not in PROMPTS["directive"]["content"]


def test_every_style_asks_for_plain_speech_and_names_the_figures_the_model_keeps_reaching_for():
    """The replays of 2026-11-23: DeepSeek's own habits (a feeling that lands, comes out sideways, sits on top, leaves no room)
    stayed whatever the setting; naming them and what to say instead cut them from 7 in six replies to 4."""
    for style in ("supportive", "reflective"):
        content = PROMPTS[style]["content"]
        assert "contractions" in content and "Describe what happens, not what it is like" in content
        for habit in ("lands", "sideways", "sits on top of something", "comes down hard", "leaves no room"):
            assert habit in content, habit
        assert "tell me this isn't new" not in content and "You can't hold up both sides alone" not in content


def test_directive_finds_contradictory_evidence_at_d_and_offers_buttons_only_on_concrete_questions():
    """muhammad's Directive file, 2026-11-23."""
    assert "### Recognizing contradictory evidence" in DIRECTIVE
    assert "Do not declare D complete simply because the person has given one contradictory example." in DIRECTIVE
    assert "On chat replies that ask about something concrete" in DIRECTIVE
    assert "Never introduce an unsupported belief, feeling, or event." in DIRECTIVE


OVERSEER = parse_prompt(PROMPTS_DIR / "overseer.md")

# The lines code used to cut from a reply before it was sent, as a person would say them: each one, and for a line
# with many forms, the words it is built from.
STOCK_PHRASES = (
    "that's a hard one", "hard, heavy, rough, tough, lonely, frustrating, difficult or painful",
    "one, thing, pair, place, spot, way, combination, stretch or road",
    "a lot to carry", "a lot, heavy, too much, a heavy thing or a hard thing",
    "to carry, to hold, to sit with or to be holding",
    "a big thing to carry", "heavy, hard or big thing", "a hard thing to call",
    "would wear anyone down", "get, wear, weigh, hang over or leave",
    "put that in your mouth",
    "that's a real shift", "real, good, big, great or fair",
    "shift, place, point, answer, reading, cost or thing to want",
    "you got there yourself", "that costs something", "good place to land", "the doubt is fair",
    "you're right", "you're absolutely right",
    "where does that leave", "both sides are on the table", "its own kind of", "took the trouble",
    "that was a clumsy way", "i truly empathize", "don't worry",
)
HABITUAL_FIGURES = ("lands", "sits on top of something", "comes out sideways", "comes down hard", "has nowhere to go",
                    "closes a door", "leaves no room")


def test_the_overseer_prompt_holds_the_safety_section_word_for_word():
    assert section(OVERSEER["content"], "# Safety") == (FIXTURES / "safety_section.md").read_text().strip()


def test_the_overseer_prompt_names_every_stock_pattern():
    habits = section(OVERSEER["content"], "# Habits").lower()
    for phrase in STOCK_PHRASES + HABITUAL_FIGURES:
        assert phrase in habits, phrase


def test_the_overseer_prompt_names_every_field_and_value_of_the_review():
    fields = section(OVERSEER["content"], "# What you fill in")
    choices = [Checks.model_fields[name].annotation for name in Checks.model_fields]
    choices += [Review.model_fields["verdict"].annotation, Rejected.model_fields["kind"].annotation]
    choices += [Underneath.model_fields["kind"].annotation, get_args(Underneath.model_fields["answer"].annotation)[0]]
    named = [*Review.model_fields, *Checks.model_fields, *Rejected.model_fields, *Reading.model_fields,
             *Underneath.model_fields]
    named += [value for choice in choices for value in get_args(choice)]
    for name in named:
        assert f"`{name}`" in fields, name


def test_the_overseer_reads_two_layers_and_settles_a_guess_without_a_yes():
    reading = section(OVERSEER["content"], "# The reading")
    assert "No yes is needed" in reading and "copied exactly" in reading and "counts for this reply" in reading
    assert "they took this as theirs" in reading


def test_an_offer_rests_on_a_belief_at_fits_and_a_correction_is_recorded_once():
    move = section(OVERSEER["content"], "# The move")
    assert "A belief stands at fits" in move and "Mani said the belief back in an earlier reply" not in move
    assert "never also here" in section(OVERSEER["content"], "# What you fill in")


def test_the_overseer_sends_back_a_rewritten_reason_and_a_line_that_needs_a_what():
    checks = section(OVERSEER["content"], "# Faithful and plain")
    assert "`rewrote`" in checks and "`unclear`" in checks
    assert "where does that leave you" in checks.lower()


def test_the_overseer_reads_blame_and_early_advice_as_labels():
    labels = section(OVERSEER["content"], "# Style")
    assert "perspective" in labels and "unasked advice" in labels


def test_the_overseer_prompt_has_no_imran():
    content = OVERSEER["content"].lower()
    assert not any(word in content for word in ("work late", "disturb them", "drifted apart", "want to bother"))


def test_the_overseer_runs_on_the_reflective_writer_s_model_and_hosts_at_high_effort():
    reflective = PROMPTS["reflective"]
    assert OVERSEER["model_id"] == reflective["model_id"] and OVERSEER["routing"] == reflective["routing"]
    assert OVERSEER["model_parameters"] == {"reasoning_effort": "high", "temperature": 0.3}
