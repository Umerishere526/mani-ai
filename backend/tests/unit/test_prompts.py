# ABOUTME: What each style's prompt file must hold for the code it works with: the safety section word for word, the
# ABOUTME: reply's fields, one host. Read from the files, no model.

from pathlib import Path

from scripts.seed import PROMPTS_DIR, parse_prompt

STYLES = ("directive", "supportive", "reflective")
PROMPTS = {style: parse_prompt(PROMPTS_DIR / f"mani-{style}.md") for style in STYLES}
MANI = PROMPTS["directive"]["content"]
FIXTURES = Path(__file__).parent.parent / "fixtures"


def section(text: str, heading: str) -> str:
    """The text from `heading` to the next line that starts a top-level heading."""
    start = text.index(heading)
    end = text.find("\n# ", start + len(heading))
    return text[start:end if end != -1 else len(text)].strip()


def test_the_safety_section_is_kept_word_for_word_in_every_style():
    for prompt in PROMPTS.values():
        assert section(prompt["content"], "# Safety") == (FIXTURES / "safety_section.md").read_text().strip()


def test_every_style_describes_the_reply_s_fields():
    for prompt in PROMPTS.values():
        for field in ("situation", "core", "core_confirmed", "wants", "came_for", "on_now", "options", "rejected",
                      "feelings"):
            assert f"`{field}`" in prompt["content"], field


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
    for prompt in PROMPTS.values():
        assert "Suggest, in every style." in prompt["content"]
        assert "words they could use with someone, as an option they can change" in prompt["content"]
        assert "You never give solutions in the chat" not in prompt["content"]


def test_directive_works_out_a_next_step_before_how_they_feel():
    assert "begin working out one concrete next step" in MANI and "Better, Clearer, About the same" in MANI
    for style in ("supportive", "reflective"):
        assert "Stronger, More focused and Still a bit tired" in PROMPTS[style]["content"]


def test_the_chat_runs_on_one_host_with_no_fallback():
    """Live runs of 2026-11-23: 9 conversations went to Crusoe and 2 to Together, which were sent about 2,000 fewer
    tokens, so runs of the same opening differed by host (muhammad: one host, 2026-11-23)."""
    for prompt in PROMPTS.values():
        assert prompt["routing"]["only"] == ["crusoe"] and prompt["routing"]["allow_fallbacks"] is False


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
    """The live chats of 2026-11-23 showed these faults in every style; Lolly's "how could you test it" was Directive's."""
    text = DIRECTIVE
    assert "I'd like to understand" not in text and "what you'd like to understand" not in text
    assert "ask whether they would like to go through it together" in text and 'Never ask "how could you test it"' in text
    assert "How might you test that belief" not in text and "How could you test that thought" not in text
    for rule in ("never assume who someone is", "Never turn to the other person's side", "Never mark what they say",
                 "could be said to anyone", "Write American spelling", "no writing task",
                 "Not before you understand what happened", "what you want is some time back",
                 "Never ask which feeling hurt most, hardest or most strongly"):
        assert rule in text, rule
    for line in ("That's understandable.", "running on empty", "pulled in different directions", "as long as you need",
                 "what do you feel most strongly", "what do you feel first"):
        assert line not in text, line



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
    for prompt in PROMPTS.values():
        assert "Never dig another layer" not in prompt["content"] and "ask nothing more about it" in prompt["content"]
        assert "ask what that sadness is like" not in prompt["content"]


def test_supportive_and_reflective_end_with_yes_and_no_for_one_practical_thing_and_directive_does_not():
    for style in ("supportive", "reflective"):
        assert "The app shows Yes and No" in PROMPTS[style]["content"]
    assert "The app shows Yes and No" not in PROMPTS["directive"]["content"]


def test_every_style_asks_for_plain_speech_and_names_the_figures_the_model_keeps_reaching_for():
    """The replays of 2026-11-23: DeepSeek's own habits (a feeling that lands, comes out sideways, sits on top, leaves no room)
    stayed whatever the setting; naming them and what to say instead cut them from 7 in six replies to 4."""
    for prompt in PROMPTS.values():
        content = prompt["content"]
        assert "contractions" in content and "Describe what happens, not what it is like" in content
        for habit in ("lands", "sideways", "sits on top of something", "comes down hard", "leaves no room"):
            assert habit in content, habit
        assert "tell me this isn't new" not in content and "You can't hold up both sides alone" not in content


def test_directive_hears_every_feeling_stays_with_it_and_never_argues_with_it():
    """muhammad, 2026-11-23: the scored Directive chat named one feeling of its own in 20 replies and argued "feels weird"
    away twice."""
    assert "Every feeling they name or show gets a plain word from you" in DIRECTIVE
    assert "Never argue with a feeling" in DIRECTIVE
    assert "Pushing back on self-judgment" not in DIRECTIVE and "Staying with a self-judgment" in DIRECTIVE


def test_a_directive_reply_is_a_feeling_heard_one_move_and_one_question_and_no_example_tells_a_conclusion():
    assert "a feeling heard, one thing that moves forward, one question" in DIRECTIVE
    for line in ("Being a good sister doesn't mean saying yes every time", "Her needing help is one thing",
                 "I can see why you feel torn"):
        assert line not in DIRECTIVE, line


def test_directive_asks_never_tells_at_the_dispute_step_and_stays_there_while_they_are_not_convinced():
    assert "At D, ask, never tell" in DIRECTIVE and "D is not answered while they say" in DIRECTIVE
    assert "At E, take" in DIRECTIVE


def test_directive_buttons_are_for_concrete_questions_and_never_for_feelings_beliefs_or_what_something_says_about_them():
    rule = "Never on a question about what they feel, what they believe or what something says about them"
    assert rule in DIRECTIVE
    assert all(rule not in PROMPTS[style]["content"] for style in ("supportive", "reflective"))


def test_directive_opens_a_stage_with_what_it_heard_never_a_mark_and_offers_a_step_never_a_run_of_orders():
    assert "never a mark" in DIRECTIVE and "clear activating event" not in DIRECTIVE
    assert "never a run of orders" in DIRECTIVE
