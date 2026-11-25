# ABOUTME: What the shared writer prompt, the voice files, the overseer's and the verifier's prompts must hold for the
# ABOUTME: code they work with: a root naming no style, voices that hold wording only, safety only in the overseer's.

import re
from pathlib import Path
from typing import get_args

from mani.chat.facts import VERIFIER_PROMPT, WRITER_PROMPT, voice_name
from mani.chat.pipeline import NOTE_HEADING
from mani.chat.reply import Checks, Hint, Reading, Rejected, Review, Underneath
from mani.chat.verify import Miss, Verification
from mani.models.rows import SupportStyle
from mani.prompts.cache import REQUIRED_PROMPTS
from scripts.seed import FRAMEWORKS_DIR, PROMPTS_DIR, RETIRED_PROMPTS, parse_prompt

STYLES = tuple(style.value for style in SupportStyle)
PROMPTS = {path.stem: parse_prompt(path) for path in sorted(PROMPTS_DIR.glob("*.md"))}
CHAT = PROMPTS[WRITER_PROMPT]["content"]
VOICES = {style: PROMPTS[voice_name(style)]["content"] for style in STYLES}
# Everything a writer can read: the shared prompt and each voice.
WRITER_TEXTS = {WRITER_PROMPT: CHAT, **{voice_name(style): text for style, text in VOICES.items()}}
FIXTURES = Path(__file__).parent.parent / "fixtures"


def section(text: str, heading: str) -> str:
    """The text from `heading` to the next line that starts a top-level heading."""
    start = text.index(heading)
    end = text.find("\n# ", start + len(heading))
    return text[start:end if end != -1 else len(text)].strip()


STYLE_WORDS = ("Directive", "Supportive", "Reflective", "this style", "your style's")


def test_the_shared_prompt_names_no_style():
    """A style-only clause inside shared text ("in Directive, one idea") leaked into Reflective (journal, 2026-11-19)."""
    for word in STYLE_WORDS:
        assert word not in CHAT, word


def test_a_voice_file_holds_wording_only():
    for style, content in VOICES.items():
        for field in ("`action`", "`stage`", "`route`", "`options`", "`notes`", "`framework`", "set `action`"):
            assert field not in content, (style, field)


def test_each_voice_opens_with_the_client_s_definition_of_its_style():
    definitions = {"directive": "Directive style: clear, concise, and focused",
                   "supportive": "Supportive style: warm, understanding, and encouraging",
                   "reflective": "Reflective style: thoughtful, curious, and exploratory"}
    for style, definition in definitions.items():
        assert definition in VOICES[style].split("\n\n")[1], style


def test_every_style_has_a_voice_row_that_is_required():
    assert WRITER_PROMPT == "mani-chat"
    assert set(REQUIRED_PROMPTS) >= {WRITER_PROMPT, "voice-directive", "voice-supportive", "voice-reflective"}
    for style in STYLES:
        assert voice_name(style) in REQUIRED_PROMPTS and PROMPTS[voice_name(style)]["name"] == voice_name(style)


def test_the_three_style_prompts_are_retired():
    for style in STYLES:
        assert f"mani-{style}" not in PROMPTS and f"mani-{style}" in RETIRED_PROMPTS
        assert f"mani-{style}" not in REQUIRED_PROMPTS


def test_no_prompt_holds_imran():
    """The scenario of muhammad's test chat stays out of everything a model reads, or the model copies it."""
    texts = {name: prompt["content"] for name, prompt in PROMPTS.items()}
    texts["abcde"] = (FRAMEWORKS_DIR / "abcde.md").read_text()
    for name, text in texts.items():
        for word in ("work late", "disturb them", "drifted apart", "want to bother"):
            assert word not in text.lower(), (name, word)


def test_no_writer_text_mentions_safety_fields_or_the_route_situation():
    """The overseer owns safety and the rejected readings, and the route keeps only what they came for."""
    for name, content in WRITER_TEXTS.items():
        for gone in ("# Safety", "`safety`", "### safety", "`rejected`", "### rejected", "`situation`", "`wants`",
                     "`on_now`", "safety worry", "safety concern", "safety question"):
            assert gone not in content, (name, gone)
    assert "another part of Mani handles safety" in CHAT
    assert f'headed "{NOTE_HEADING}"' in CHAT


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


def test_the_shared_prompt_has_examples_that_join_two_things_they_said():
    """The examples used to say one thing back, and the model copies examples: every voice reads a reply that hands
    back two details from what the person said earlier in the same example."""
    examples = CHAT.split("<!-- joins -->")[1:]
    assert examples
    for example in examples:
        said, joined = [], False
        for speaker, speech in SPEECH.findall(example.split("\n# ")[0].split("\n## ")[0]):
            if speaker == "User":
                said.append(speech)
            elif details_handed_back(speech, said) >= 2:
                joined = True
        assert joined, example[:200]


def test_the_shared_prompt_describes_the_draft_s_fields():
    for field in ("came_for", "came_for_when", "options", "feelings"):
        assert f"`{field}`" in CHAT or f"### {field}" in CHAT, field


def test_the_shared_prompt_says_the_anchors_and_never_skips_a_stage():
    """muhammad, 2026-11-23."""
    assert "say its line" in CHAT and "Never skip a stage" in CHAT


def test_a_reply_says_one_stage_line_and_never_runs_into_d():
    """muhammad, 2026-11-25: the start of a set said A's, B's and C's lines in one reply."""
    assert "move on to the next stage's line and question in the same reply" not in CHAT
    assert "A reply says at most one stage's line" in CHAT
    assert "never into D's work before D's line" in CHAT


def test_one_practical_idea_is_given_in_every_voice_as_a_possibility():
    """muhammad, 2026-11-24: one idea when they ask, or when Mani judges they need one, always as a possibility."""
    assert "When they ask what to do, or you judge they need practical help, give one idea" in CHAT
    assert "as a possibility they can take or change" in CHAT
    assert "words they could use with someone, as an option they can change" in CHAT
    assert "Offer one realistic starting point based on the actual situation." in CHAT
    for name, content in WRITER_TEXTS.items():
        assert "You never give solutions in the chat" not in content and "Never advice" not in content, name


def test_after_a_set_every_voice_works_out_a_next_step_and_then_the_app_asks_how_they_feel():
    """muhammad, 2026-11-24: one flow, and the feeling buttons Stronger, More focused and I'm not sure yet."""
    after = CHAT[CHAT.index("## 7.2 After the framework"):CHAT.index("## 7.3")]
    assert "Identify one practical next step." in after and "Work out the step together." in after
    assert after.index("Work out the step together.") < after.index("Stronger, More focused and I'm not sure yet")
    assert "Keep Chatting, Go to Library and Finish for Now" in after
    for name, content in WRITER_TEXTS.items():
        for gone in ("Still a bit tired", "Yes and No", "one practical thing", "About the same", "Still struggling"):
            assert gone not in content, (name, gone)


def test_the_app_asks_how_they_feel_and_no_writer_text_asks_it():
    """The live test of 2026-11-24: the writer asked how they feel in its own words on the reply that finished E, with
    no buttons, and code showed them a reply later. Code asks it once, with the buttons; the writer never asks it, and
    the overseer refuses a draft that does."""
    for name, text in WRITER_TEXTS.items():
        asks = re.findall(r"(\w+ )?\bask how they feel", text, flags=re.IGNORECASE)
        assert all(before.lower() == "never " for before in asks), (name, asks)
        assert not re.search(r"How are you feeling(?! about)", text), name
    for style, text in VOICES.items():
        assert "How they feel:" not in text, style
    after = CHAT[CHAT.index("## 7.2 After the framework"):CHAT.index("## 7.3")]
    assert ("settle it in a sentence, ask nothing, and set `action` to `finish`. The app then asks how they feel now, "
            "with the buttons Stronger, More focused and I'm not sure yet. Never ask how they feel yourself.") in after


def test_the_chat_tries_crusoe_first_and_deepinfra_only_when_it_fails():
    """Live runs of 2026-11-23: 9 conversations went to Crusoe and 2 to Together, which were sent about 2,000 fewer
    tokens, so runs of the same opening differed by host (muhammad: one host, 2026-11-23). The call's settings are the
    shared prompt's; each voice row carries the same ones."""
    for name in WRITER_TEXTS:
        prompt = PROMPTS[name]
        routing = prompt["routing"]
        assert routing["only"] == routing["order"] == ["crusoe", "deepinfra"] and routing["allow_fallbacks"] is False
        assert routing["zdr"] is True and prompt["model_id"] == PROMPTS[WRITER_PROMPT]["model_id"]
        assert prompt["model_parameters"] == {"reasoning_effort": "high", "temperature": 0.3}


def test_the_formula_that_opened_every_reply_of_the_live_chat_is_gone():
    """The files taught "I'd like to understand…" as a rule and an example, and the model used it in every reply."""
    for name, text in WRITER_TEXTS.items():
        assert "I'd like to understand" not in text and "what you'd like to understand" not in text, name


def test_a_possibility_question_is_about_meaning_and_never_ranks_feelings():
    assert "Never ask which feeling hurt most, hardest or most strongly" in CHAT
    for name, text in WRITER_TEXTS.items():
        assert "what do you feel most strongly" not in text and "what do you feel first" not in text, name


def test_the_lead_in_ties_to_what_they_said_and_asks_whether_to_go_through_it_together():
    """Lolly, 2026-11-23: "how could you test it" confused her, and the live chat's person said "test it how?"."""
    assert "ask whether they would like to go through it together" in CHAT
    assert 'Never ask "how could you test it"' in CHAT
    for name, text in WRITER_TEXTS.items():
        assert "How might you test that belief" not in text and "How could you test that thought" not in text, name
    assert "Would you like to work through a few questions?" in VOICES["directive"]


def test_the_shared_prompt_carries_the_rules_the_live_chats_broke():
    for rule in ("Answer all of their latest message", "Never assume someone's gender or relationship",
                 "Never assume another person's intentions or motives", "Never turn to the other person's side",
                 "Never mark what they say", "could be said to anyone", "Do not use generic stock phrases",
                 "Use everyday American English", "Write American spelling", "no writing task",
                 "Not before you understand what happened", "Understand before advising",
                 'Avoid:\n"What does this say about you?"'):
        assert rule in CHAT, rule


# The rules for reading the person and for D, from the videos (the spec of 2026-11-24, sections 5 and 6).
WRITER_RULES = ('Never check it with a bare "Is that right?"', "Their reasons stay as they gave them",
                "Never ask about an idea or a stance", "ask again in one short plain sentence about their situation",
                "At D, ask about the proof", "When D shows the belief is borne out",
                "Unasked, an idea waits until you understand what happened",
                "starts from something they have said already works for them",
                "When they say they have to go while the set is running")


def test_the_shared_prompt_carries_the_reading_and_proof_rules():
    for rule in WRITER_RULES:
        assert rule in CHAT, rule


def test_keeping_their_strongest_words_is_one_rule_for_every_voice():
    """Keeping their strongest words is how Mani hears pain, not wording (muhammad, 2026-11-24)."""
    assert "keep the strongest words they used" in CHAT
    for style, voice in VOICES.items():
        assert "strongest words" not in voice, style


# muhammad's lines from 2026-11-24, their Plain side rewritten by him on 2026-11-25 to his three principles.
MUHAMMAD_AFTER = (
    "Maybe the words are the harder part, because they're the thing you can't take back.",
    "You know you don't want to treat him that way, and you've said those things anyway. Is that what's been "
    "bothering you?",
    "I wonder if you're worried you hurt him.",
    "You haven't talked since, on top of what was said. Is that making it harder to move past what happened?",
)


def test_the_shared_prompt_carries_muhammad_s_four_pairs_word_for_word():
    sounds = section(CHAT, "# 10. How you sound")
    for line in MUHAMMAD_AFTER:
        assert line in sounds, line


def test_the_shared_prompt_never_asks_for_a_thought_or_belief_by_name_and_leaves_a_true_one_unquestioned():
    """The spec of 2026-11-24, section 3: a thought comes out in their own words, and a set questions only what hurts
    more than the facts support."""
    assert 'Never ask "what\'s your thought" or "what\'s your belief"' in CHAT
    assert "true statement about what they did" in section(CHAT, "# 4. Finding the core")


def test_the_guard_keeps_questions_to_guesses():
    """24 of 24 Directive replies ended in a question (2026-11-24), and three of the four pairs end in one."""
    assert "not to every reply" in section(CHAT, "# 10. How you sound")


def test_no_writer_text_asks_the_writer_to_confirm_the_core():
    """Code keeps the reading of what is underneath and hands it to the writer, so the writer neither marks nor
    confirms it."""
    for name, text in WRITER_TEXTS.items():
        assert "core_confirmed" not in text and "`core`" not in text and "Is that it?" not in text, name


def test_supportive_and_reflective_differ_in_nature():
    """The two were the same text but for one paragraph (found 2026-11-23); each voice now says what it alone does."""
    supportive, reflective = VOICES["supportive"], VOICES["reflective"]
    assert "Acknowledge what they are going through once" in supportive
    assert "Acknowledge what they are going through once" not in reflective
    assert "The finding is theirs" in reflective and "The finding is theirs" not in supportive
    assert "offer a perspective gently" in supportive and "never as an explanation of them" in reflective
    for only_a_voice_s in ("Acknowledge what they are going through once", "The finding is theirs"):
        assert only_a_voice_s not in CHAT


def test_no_example_shows_what_a_rule_forbids():
    """Opus's review, 2026-11-23: the Reflective example drew a conclusion its own rule forbade, and the model copies
    examples."""
    for name, text in WRITER_TEXTS.items():
        for line in ("You can care about her and still have limits.", "Her needing help is one thing.",
                     "That's understandable.", "running on empty", "pulled in different directions",
                     "Thank you for telling me", "as long as you need", "It doesn't prove he wants you out",
                     "tell me this isn't new", "You can't hold up both sides alone"):
            assert line not in text, (name, line)


def test_the_supportive_and_reflective_lead_ins_say_what_they_want():
    assert "when what you want is" in VOICES["supportive"] and "when you want" in VOICES["reflective"]


def test_reflective_gives_an_insight_at_the_right_moment_as_a_reading():
    """muhammad, 2026-11-23: the live Reflective chat explained her in every reply."""
    assert "give an insight only when the moment is right" in VOICES["reflective"]
    for name, text in WRITER_TEXTS.items():
        assert "Each reply gives them something they did not say themselves" not in text, name


def test_possible_answers_are_buttons_only_on_concrete_questions_and_the_set_is_never_named_to_them():
    assert "On chat replies that ask about something concrete" in CHAT
    assert "up to three short possible answers" in CHAT
    assert "Never introduce an unsupported belief, feeling, or event." in CHAT
    assert 'Never say "set", "stage" or "framework" to them' in CHAT


def test_a_stage_the_chat_already_answers_is_not_dug_into():
    assert "ask nothing more about it" in CHAT
    assert "Ask only for information that is missing." in CHAT and "Never make the person repeat their story." in CHAT
    for name, text in WRITER_TEXTS.items():
        assert "ask what that sadness is like" not in text, name


def test_a_question_comes_from_another_aspect_or_another_persons_view():
    """muhammad, 2026-11-25: questions close to the client's lists sounded as if Mani forgot what they said."""
    assert "from a different aspect of it, or from another person's point of view" in CHAT
    assert "built from the details they gave" in CHAT
    assert "If she knew how much this was bothering you, what do you think she'd want you to do?" in CHAT


def test_the_shared_prompt_asks_for_plain_speech_and_names_the_figures_the_model_keeps_reaching_for():
    """The replays of 2026-11-23: DeepSeek's own habits (a feeling that lands, comes out sideways, sits on top, leaves no room)
    stayed whatever the setting; naming them and what to say instead cut them from 7 in six replies to 4."""
    assert "contractions" in CHAT and "Describe what happens, not what it is like" in CHAT
    for habit in ("lands", "sideways", "sits on top of something", "comes down hard", "leaves no room"):
        assert habit in CHAT, habit


def test_d_finds_contradictory_evidence():
    """muhammad's Directive file, 2026-11-23, now every voice's."""
    assert "### Recognizing contradictory evidence" in CHAT
    assert "Do not declare D complete simply because the person has given one contradictory example." in CHAT


OVERSEER = PROMPTS["overseer"]

# The stock lines code sends a draft back for, as a person would say them: each one, and for a line with many forms,
# the words it is built from.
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
    "i hear you", "that makes complete sense", "complete, total or perfect", "i can imagine how",
    "i can only imagine how", "it sounds like you're navigating",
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
             *Underneath.model_fields, *Hint.model_fields]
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


def test_the_overseer_judges_plain_by_the_five_triggers_and_the_table():
    """67 of 68 live replies passed `plain` when it caught only a line they would have to ask about (2026-11-24)."""
    checks = section(OVERSEER["content"], "# Faithful and plain")
    for phrase in ("two ideas", "analysis phrase", "adds nothing", "a feeling they didn't name", "would do"):
        assert phrase in checks and phrase in Checks.model_fields["plain"].description, phrase
    assert '"it\'s bothering you"' in checks and '"things feel distant between you"' in checks


def test_the_writer_and_the_overseer_hold_the_same_everyday_phrase_table():
    """The overseer sends back what the writer was told to avoid, so the two lists are one."""
    rows = [line for line in section(OVERSEER["content"], "# Faithful and plain").splitlines() if " → " in line]
    assert len(rows) == 8
    sounds = section(CHAT, "# 10. How you sound")
    for row in rows:
        assert row in sounds, row


def test_the_overseer_reads_a_stated_thought_as_a_belief_and_a_true_judgment_as_other():
    reading = section(OVERSEER["content"], "# The reading")
    kind = Underneath.model_fields["kind"].description
    assert "prediction" in reading and "true judgment of what they did" in reading
    assert "prediction" in kind and "true judgment of what they did" in kind


def test_the_overseer_sends_back_a_question_already_asked():
    sent = OVERSEER["content"][OVERSEER["content"].index("## What you are sent"):OVERSEER["content"].index("# Safety")]
    assert "already asked" in section(OVERSEER["content"], "# The cadence") and "This reply asks" in sent


def test_the_overseer_sends_back_a_question_that_could_be_asked_of_anyone():
    circling = OVERSEER["content"][OVERSEER["content"].index("**Circling**"):]
    assert "could be asked of anyone at this point" in circling


def test_the_overseer_reads_blame_and_early_advice_as_labels():
    labels = section(OVERSEER["content"], "# Style")
    assert "perspective" in labels and "unasked advice" in labels


def test_no_labeling_passes_no_yes_or_no_and_holds_the_strongest_words_in_every_style():
    labels = section(OVERSEER["content"], "# Style")
    no_labeling = labels[labels.index("**No labeling, in every style.**"):]
    assert "is that right?" not in labels and "asked as a question about their life" in no_labeling
    assert "sums up their pain and leaves out the strongest words they used" in no_labeling
    assert "Supportive and Reflective:" not in labels


def test_the_overseer_reads_their_message_before_it_judges_the_draft():
    steps = OVERSEER["content"][OVERSEER["content"].index("You do five things"):OVERSEER["content"].index("You never write")]
    assert "two layers" in steps and "`reading`" in steps


def test_the_overseer_runs_on_the_writer_s_model_and_hosts_at_high_effort():
    writer = PROMPTS[WRITER_PROMPT]
    assert OVERSEER["model_id"] == writer["model_id"] and OVERSEER["routing"] == writer["routing"]
    assert OVERSEER["model_parameters"] == {"reasoning_effort": "high", "temperature": 0.3}


def test_the_overseer_reads_style_as_wording_only():
    style = section(OVERSEER["content"], "# Style")
    assert "gives advice" not in style and "how it is said" in style


def test_the_overseer_cadence_has_one_order_after_a_set():
    cadence = section(OVERSEER["content"], "# The cadence")
    assert "the style's own order" not in cadence and "next step" in cadence


def test_a_stage_needs_a_set_behind_it_and_a_request_for_the_questions_is_an_offer():
    """The live chat of 2026-11-24: after an offer lapsed they asked for the questions, the writer ran the set itself
    with no set behind it, and the overseer approved the stage."""
    move = section(OVERSEER["content"], "# The move")
    assert ("When the facts show no set running, no offer open and no tap that starts one, `stage` is null: refuse a "
            "draft that names a stage, says a stage's line or asks a stage's question; if they asked for the "
            "questions, the move is `offer` when the facts allow one, and otherwise `none`, answering them in the "
            "chat.") in move
    offering = section(CHAT, "# 5. Offering the questions")
    assert ("When they ask for the questions and none is offered right now, offer them when the facts allow one: set "
            "`action` to `offer` with the set's id and say in a sentence what it would help with; the app shows the "
            "buttons. Otherwise answer them in the chat. Never start the questions yourself.") in offering


VERIFIER = PROMPTS[VERIFIER_PROMPT]


def test_the_verifier_prompt_is_required_and_reports_only_misses():
    content = VERIFIER["content"]
    assert VERIFIER_PROMPT in REQUIRED_PROMPTS and VERIFIER["name"] == VERIFIER_PROMPT
    for name in ("model_id", "model_parameters", "routing"):
        assert VERIFIER[name] == OVERSEER[name], name
    for kind in get_args(Miss.model_fields["kind"].annotation):
        assert f"### `{kind}`" in content, kind
    filled = section(content, "## What you fill in")
    for name in (*Verification.model_fields, *Miss.model_fields):
        assert f"`{name}`" in filled, name
    assert "**Empty is the usual answer.**" in content and "You never write the reply" in content


def test_outside_the_step_that_questions_the_belief_no_other_view_of_a_reason_is_offered():
    rule = ("Never offer another way to see a reason they gave, or a fact that cuts against it, outside the step of a "
            "set that questions the belief: take it as their reason and work from it.")
    assert rule in CHAT
    assert "- offers another way to see a reason they gave, or a fact that cuts against it, outside the step of a set " \
           "that questions the belief;" in section(OVERSEER["content"], "# Faithful and plain")
    assert "another way to see a reason" in Checks.model_fields["faithful"].description
    assert "A fair other view" not in PROMPTS["voice-reflective"]["content"]


def test_a_gentle_or_fair_perspective_is_about_what_they_feel_want_or_conclude_never_a_reason_they_gave():
    assert "about what they feel or want, never about a reason they gave" in VOICES["supportive"]
    assert "a fair perspective on a conclusion they drew (never on a reason they gave)," in CHAT


FIRST_REPLIES = {
    "directive": ("Are you being asked to do more than you can reasonably manage?",
                  "What happened this time? And what makes it feel like another failure?"),
    "supportive": ("I'm sorry it feels like that again. What happened this time?",
                   "That sounds embarrassing. What happened in the meeting?"),
    "reflective": ("'Again.' I wonder if the previous setbacks are making this one harder to deal with. What happened?",
                   "Something about that meeting seems to have stayed with you."),
}


def test_a_feeling_they_did_not_name_is_offered_never_stated():
    """muhammad, 2026-11-25: "Being stuck between options can wear you down…" stated what they never said."""
    assert "Use the feeling they named, in their own word: if they said angry, say angry" in CHAT
    assert '"I wonder if…", "Could it be…", "Maybe…", or an observation that leaves room' in CHAT
    assert "When nothing needs interpreting, don't interpret" in CHAT
    assert "Tentative wording is for a reading, not the opening of every reply." in CHAT
    assert "Two things they said, put side by side, stay a plain statement." in CHAT


def test_each_voice_has_muhammads_first_replies():
    for style, lines in FIRST_REPLIES.items():
        for line in lines:
            assert line in VOICES[style], (style, line)


def test_no_example_states_a_feeling_they_did_not_name():
    for name, text in WRITER_TEXTS.items():
        for line in ("can be frustrating. What's been happening", "can be discouraging, especially when",
                     "can feel disappointing, especially when", "in front of everyone can be uncomfortable",
                     "That must have been uncomfortable", "That's disappointing, especially",
                     "clearly upset you", "Being turned down would sting", "I can see why you're frustrated",
                     "made it difficult to refuse", "That sounds tiring", "I can see why you feel torn",
                     "would the guilt still be there", "You're frustrated because",
                     "You're worried about making the wrong decision", "the specific frustration",
                     "would feel embarrassing"):
            assert line not in text, (name, line)


def test_examples_name_back_the_feeling_they_named():
    """muhammad, 2026-11-25: angry stays angry; exhausted and awful are never reread as guilt."""
    assert 'MANI: "You\'re angry with him. What did he do?"' in CHAT
    assert '"You love helping her, you\'re exhausted, and saying no feels awful.' in VOICES["supportive"]
    assert "After they said they're fed up:" in VOICES["directive"]
    assert '"Everyone else knew before you did. What was it like finding that out?"' in CHAT


def test_a_supportive_first_reply_to_one_feeling_may_be_short():
    """muhammad, 2026-11-25: his first replies run 7 to 20 words, under the 60-word floor for early replies."""
    assert "A first reply to a single feeling can be as short as the examples." in VOICES["supportive"]


def test_directive_may_ask_a_two_part_question_about_one_thing():
    """muhammad, 2026-11-25: a two-part question when it makes sense, not always; never two about different things."""
    assert "not on every reply, a question can come in two parts about one thing" in VOICES["directive"]
    assert "Never two questions about different things." in VOICES["directive"]
    assert "A two-part question your voice allows counts as one." in CHAT
    assert "two questions about different things, or two parts on every reply, are not" in OVERSEER["content"]


def test_the_overseer_reads_an_unnamed_feeling_as_stated():
    assert '"That sounds [a feeling they didn\'t name]"' in OVERSEER["content"]


def test_the_overseer_refuses_the_feelings_check_but_not_a_feeling_about_one_thing():
    """muhammad's approval, 2026-11-25."""
    assert ("- Any move: refuse a draft that asks how they feel now, the question the app asks with its buttons after "
            "the reply that settles the next step and after one whose move is `feelings`. A question about how they "
            "feel about one thing they told you is not that question.") in OVERSEER["content"]
    assert "refuse a draft that asks how they feel. The app asks it" not in OVERSEER["content"]


def test_the_overseer_allows_a_later_stage_s_question_before_the_one_that_questions_the_belief():
    text = OVERSEER["content"]
    assert ("and a draft whose question does the work of the stage that questions the belief, or of a later stage, "
            "before that stage's line is said (D or E in ABCDE; Step 3 or later in Thought Reframe) (a question "
            "that belongs to a later stage before that one, asked without its line, is allowed)") in text
    assert "does D's or E's work before D's line" not in text
    assert "belongs to another stage than the one it names" not in text


def test_the_stage_field_allows_a_question_that_runs_ahead_and_the_verifier_does_not_miss_it():
    assert ("Use the stage the set is on, or the one whose line this reply says, even when your question runs ahead "
            "to a later stage before the one that questions the belief.") in CHAT
    assert "Use the stage whose question is being asked." not in CHAT
    assert ("Asking a later stage's question without its line, before the stage that questions the belief, is not a "
            "miss.") in VERIFIER["content"]


def test_circling_and_the_supportive_line_and_plain_match_the_approved_wording():
    text = OVERSEER["content"]
    assert ("when it asks about something they already told Mani, its question could be asked of anyone at this "
            "point: it is not built from the details they gave, or it asks what they answered from the same side, "
            "where a different aspect or another person's point of view would show Mani remembers;") in text
    assert "gives a few sentences that show it understands what they told it, in their own words for how it feels, before anything else" in text
    assert "gives a few sentences to what this is like for them" not in text
    assert '("I wonder if…", "Could it be…", "Maybe…", or an observation that leaves room)' in text
    assert "That makes me think" not in text
    assert "a guess about what is bothering them is offered or asked, not told." in CHAT
    assert "is asked, not told" not in CHAT


BAR = "what happened, what it is doing to them, what it means to them and what they want"


def test_help_they_did_not_ask_for_waits_for_one_bar_in_the_writer_and_the_overseer():
    """muhammad, 2026-11-25: Directive advised at its fourth reply because the overseer's bar was lower than the writer's."""
    assert f"Not before you understand {BAR}, unless they ask for help." in CHAT
    assert f"Unasked, an idea waits until you understand {BAR}. When they ask for help, give it in that reply." in CHAT
    assert f"gives unasked advice before Mani understands {BAR}." in OVERSEER["content"]
    for name, prompt in PROMPTS.items():
        assert "said back what they are going through" not in prompt["content"], name


def test_directive_s_examples_stay_with_a_feeling_and_ask_the_concrete_question():
    directive = VOICES["directive"]
    assert '"You said you dread Monday mornings. What goes through your mind when you picture walking in?"' in directive
    assert '"You feel you have to say yes. What do you think would happen if you didn\'t?"' in directive
    assert "and don't copy their shape every time." in directive
    for text in WRITER_TEXTS.values():
        assert "would it say about you" not in text
