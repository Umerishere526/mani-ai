# ABOUTME: What one turn tells the model: the system prompt with the framework guide, and the facts block that says,
# ABOUTME: before the reply is written, what code would refuse, so the reply never offers what the app will not show.

import datetime as dt
import time
import uuid

from tests.styled import STYLE, load

facts, framework_guide, system_prompt = load("facts").facts, load("facts").framework_guide, load("facts").system_prompt
from mani.chat.safety.state import State
from mani.chat.styles import STYLES
from mani.db.threads import TurnContext
from mani.models.rows import Prompt, Thread
from mani.prompts.cache import Config
from scripts.seed import PROMPTS_DIR, STYLE_PROMPTS_DIR, parse_prompt
from tests.unit.framework.frameworks import REGISTRY, offered, running

NOW = dt.datetime(2026, 11, 17, tzinfo=dt.UTC)
PROMPTS = {name: parse_prompt(PROMPTS_DIR / file) for name, file in (
               ("mani", "mani.md"), ("mani_set", "set.md"), ("mani_offer", "offer.md"), ("mani_after_set", "after.md"))}
PROMPTS |= {name: parse_prompt(STYLE_PROMPTS_DIR / f"{s.value}{suffix}.md") for s in STYLES.values()
            for name, suffix in ((s.prompt, ""), (s.set_prompt, "-set"), (s.offer_prompt, "-offer"))}
MANI = PROMPTS["mani"]
CONFIG = Config(
    prompts={name: Prompt(id=uuid.uuid4(), name=name, content=p["content"]) for name, p in PROMPTS.items()},
    registry=REGISTRY, loaded_at=time.monotonic(),
)


def ctx(safety: str = "clear") -> TurnContext:
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=NOW, last_message_at=NOW, safety=safety)
    return TurnContext(thread=thread, profile=None, technique=None)


def facts_for(context: TurnContext, **given) -> str:
    base = {"record": {}, "style": STYLES["supportive"], "running": None, "open_offer": None, "event": None,
            "wants_title": False, "return_check": None, "answering_return": None, "end_check_asked": False,
            "holding": False, "person_messages": 5, "state": State(context.thread.safety)}
    return facts(context, CONFIG, **{**base, **given})


def test_no_offer_is_allowed_while_a_safety_worry_is_open():
    assert "You cannot offer a set of questions in this reply" in facts_for(ctx(safety="unsure"))


def test_an_offer_is_allowed_in_a_clear_conversation_with_nothing_open():
    assert "You cannot offer" not in facts_for(ctx())


def test_no_offer_is_allowed_while_one_is_open_or_after_a_framework_was_finished():
    assert "You cannot offer" in facts_for(ctx(), open_offer=offered("abcde"))
    assert "You cannot offer" in facts_for(ctx(), record={"finished": ["abcde"]})


def test_a_running_framework_names_the_next_stage_line_and_the_one_step_rule():
    text = facts_for(ctx(), style=STYLES["directive"], running=running("abcde", "activate"))
    assert '"B is for Belief."' in text and "Never move further than that." in text
    assert "You cannot offer" in text


def test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse():
    """A turn held for safety changes no framework state, so its facts never tell the model it may: Mani would say
    the next letter's line while the stored stage stays where it was."""
    moving = facts_for(ctx(safety="unsure"), running=running("abcde", "activate"), holding=True)
    assert "B is for Belief" not in moving and "Stay on this stage" in moving
    starting = facts_for(ctx(safety="unsure"), open_offer=offered("abcde"), holding=True)
    assert "A clear yes in their words starts it" not in starting
    owed = facts_for(ctx(), holding=True)
    assert "You cannot offer" in owed, "a clear thread still owes the question about a pause"


def test_the_notes_from_the_last_turn_are_handed_back():
    assert "Your notes from your last turn: boss, pushover" in facts_for(ctx(), record={"notes": "boss, pushover"})


def test_the_open_chat_is_told_each_question_asked_and_what_it_was_for():
    record = {"questions": [{"q": "What does a normal week look like?", "intent": "situation"},
                            {"q": "", "intent": "none"},
                            {"q": "What comes up when you picture saying no?", "intent": "feeling"}]}
    text = facts_for(ctx(), record=record)
    assert ('[situation] "What does a normal week look like?"; [feeling] "What comes up when you picture saying no?"'
            in text) and "Your last reply ended on a question." in text and "possibilities" not in text
    assert "[situation]" not in facts_for(ctx(), record=record, running=running("abcde", "activate"))


def test_a_run_of_replies_that_asked_tells_the_next_to_lead_with_possibilities_at_the_styles_own_length():
    """muhammad, 2026-11-25: after a run of questions Mani keeps leading, with possibilities from what they said, not
    another open question and not a reply that asks nothing. Directive's run is 3, Supportive's and Reflective's 2."""
    run = {"directive": 3, "supportive": 2, "reflective": 2}[STYLE]
    asked, quiet = {"q": "Why?", "intent": "situation"}, {"q": "", "intent": "none"}
    told = facts_for(ctx(), record={"questions": [asked] * run})
    assert f"Your last {run} replies each ended on a question" in told and "possibilities" in told
    below = facts_for(ctx(), record={"questions": [quiet] + [asked] * (run - 1)})
    assert "possibilities" not in below and "Don't ask another open question" not in below


def test_a_settled_answer_to_the_check_after_a_framework_leads_to_how_they_feel():
    """The final review, 2026-11-18: the line said to close the set, while code opens the feelings check."""
    told = facts_for(ctx(), end_check_asked=True)
    assert "ask how they feel now" in told and "close the set now" not in told


def test_the_guide_lists_every_stage_line_of_every_active_framework():
    guide = framework_guide(REGISTRY)
    for line in ("A is for Activating Event.", "E is for Effective New Belief.", "Step 1 is Identify the Thought."):
        assert line in guide


def test_the_guide_says_when_never_to_offer_each_framework():
    """The lines that protect the person (abuse, a fact that is never reframed, an OCD loop) are the one part of a
    framework the model must know before it offers, not after."""
    guide = framework_guide(REGISTRY)
    assert "Never offer it when:" in guide
    assert "In OCD this checking is the compulsion" in guide
    assert "The event itself is never questioned or reinterpreted as harmless" in guide


def test_the_system_prompt_is_mani_then_the_guide_and_the_summary_only_when_due():
    prompt = system_prompt(CONFIG, ctx(), STYLES["supportive"], summary_due=False)
    assert prompt.startswith(MANI["content"][:200]) and "A is for Activating Event." in prompt


def test_each_style_reads_its_own_file_and_never_another_styles():
    """muhammad, 2026-11-24: each style is separate, so a change to one cannot move the others. mani.md names no
    style, and a conversation's system prompt carries its style's file alone."""
    labels = {style.label for style in STYLES.values()}
    assert not any(label in MANI["content"] for label in labels)
    for style in STYLES.values():
        prompt = system_prompt(CONFIG, ctx(), style, summary_due=False)
        assert PROMPTS[style.prompt]["content"] in prompt
        assert not any(other in prompt for other in labels - {style.label}), style.label


def test_the_close_after_a_set_runs_to_the_styles_length():
    check_in = running("abcde", "feelings_check")
    assert "in one sentence" in facts_for(ctx(), style=STYLES["directive"], running=check_in)
    assert "in a sentence or two" in facts_for(ctx(), style=STYLES["reflective"], running=check_in)


def test_the_open_offer_line_says_which_step_is_showing():
    """At the lead-in, code adds the five steps after the reply, so a yes does not start the set yet; after the steps,
    a clear yes starts it and a clear no declines it."""
    lead_in = facts_for(ctx(), open_offer=offered("abcde"))
    assert "five steps follow your reply" in lead_in and "starts it" not in lead_in
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "A clear yes in their words starts it" in steps and "action to stop" in steps
    assert "from the whole story to one moment" in steps


def test_the_last_stage_asks_how_they_feel_and_the_check_in_offers_a_next_step():
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "ask how they feel now" in last and "set action to finish" in last
    check_in = facts_for(ctx(), running=running("abcde", "feelings_check"))
    assert "how they feel" in check_in and "practical next step" in check_in
    assert "ask nothing" not in check_in and "is for" not in check_in


def test_a_held_feelings_check_is_about_their_safety_and_promises_no_close():
    """The final review, 2026-11-18: held for safety, the check's line still said to ask nothing and that code closes."""
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "feelings_check"), holding=True)
    assert "ask nothing" not in held and "code closes the set" not in held and "safety" in held
    assert "say nothing about the set or a next step" in held


def test_no_offer_is_allowed_before_the_styles_earliest_message():
    floor = load("offers").OFFER_FROM_MESSAGE
    assert "You cannot offer" in facts_for(ctx(), person_messages=floor - 1)
    assert "You cannot offer" not in facts_for(ctx(), person_messages=floor)


def test_the_points_already_made_are_listed_so_the_next_reply_never_repeats_them():
    """muhammad, 2026-11-25: the same point said back again and again, when the person never brought it up."""
    told = facts_for(ctx(), record={"points": ["the reaction he fears is one he imagines"]})
    assert "Points you have already made to them" in told and "the reaction he fears is one he imagines" in told
    assert "Points you have already made" not in facts_for(ctx(), record={})


def test_the_facts_say_which_of_their_messages_this_is_how_long_ago_mani_replied_and_how_long_they_wrote():
    """Facts code already counts, handed to the model so it need not guess where the conversation stands."""
    told = facts_for(ctx(), person_messages=3, answer_words=[22, 9, 4], since_last_reply=dt.timedelta(days=2, hours=3))
    assert "This is their message 3 in this conversation" in told
    assert "Your last reply was sent 2 days ago." in told
    assert "How many words their latest messages had, oldest first: 22, 9, 4." in told
    assert "Your last reply was sent less than a minute ago." in facts_for(ctx(), since_last_reply=dt.timedelta(seconds=40))
    assert "1 hour ago" in facts_for(ctx(), since_last_reply=dt.timedelta(minutes=61))


def test_a_running_set_says_which_stage_of_how_many_and_how_many_answers_it_has_had():
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=NOW, last_message_at=NOW, message_count=12)
    context = TurnContext(thread=thread, profile=None, technique=None)
    stage = running("abcde", "belief").model_copy(update={"at_message_count": 8})
    told = facts_for(context, running=stage)
    assert "stage 2 of 5" in told and "Their answers on this stage so far, this one included: 3." in told


def test_the_word_counts_are_of_what_they_typed_never_of_a_button_they_tapped():
    from mani.models.rows import Message, MessageRole

    def said(role, content, tapped=None):
        return Message(id=uuid.uuid4(), thread_id=uuid.uuid4(), user_id=uuid.uuid4(), role=role, content=content,
                       selected_prompt=tapped, created_at=NOW)

    history = [said(MessageRole.USER, "Directive", tapped="Directive"), said(MessageRole.MANI, "How can I help?"),
               said(MessageRole.USER, "my boss keeps adding work"), said(MessageRole.MANI, "What happened?"),
               said(MessageRole.USER, "Show me how", tapped="Show me how"), said(MessageRole.MANI, "...")]
    typed_words = load("context").typed_words
    assert typed_words(history, "idk", None) == [5, 1]
    assert typed_words(history, "Start ABCDE", tapped=object()) == [5]


def test_how_a_set_goes_is_told_only_while_one_runs_or_may_start():
    """The set's rules ride with the facts, next to the stage they are about, and never fill the open chat's prompt."""
    style = STYLES[STYLE]
    shared, own = PROMPTS["mani_set"]["content"], PROMPTS[style.set_prompt]["content"]
    assert shared not in system_prompt(CONFIG, ctx(), style, summary_due=False)
    in_set = facts_for(ctx(), style=style, running=running("abcde", "belief"), in_set=True)
    assert in_set.index("Facts for this reply") < in_set.index(shared) < in_set.index(own)
    assert shared not in facts_for(ctx(), style=style)


def test_the_stage_in_force_says_what_it_is_for_and_when_it_is_answered():
    told = facts_for(ctx(), running=running("abcde", "belief"))
    belief = REGISTRY.get("abcde").stages["belief"]
    assert f"What it is for: {belief['purpose']}" in told and f"It is answered when: {belief['ready_when']}" in told


def test_how_to_offer_is_told_only_while_an_offer_may_be_made_or_is_open():
    style = STYLES[STYLE]
    shared, own = PROMPTS["mani_offer"]["content"], PROMPTS[style.offer_prompt]["content"]
    assert shared not in system_prompt(CONFIG, ctx(), style, summary_due=False)
    allowed = facts_for(ctx(), style=style, person_messages=5)
    assert "You cannot offer" not in allowed and allowed.index(shared) < allowed.index(own)
    assert own in facts_for(ctx(), style=style, open_offer=offered("abcde", "steps"))
    for refused in (facts_for(ctx(), style=style, person_messages=1), facts_for(ctx(safety="unsure"), style=style),
                    facts_for(ctx(), style=style, holding=True, open_offer=offered("abcde"))):
        assert shared not in refused and own not in refused


def test_the_set_and_offer_rules_sent_are_the_styles_own_and_never_another_styles():
    style = STYLES[STYLE]
    others = {PROMPTS[row]["content"] for s in STYLES.values() if s is not style for row in (s.set_prompt, s.offer_prompt)}
    in_set = facts_for(ctx(), style=style, running=running("abcde", "belief"), in_set=True)
    offering = facts_for(ctx(), style=style, person_messages=5)
    assert PROMPTS[style.set_prompt]["content"] in in_set and PROMPTS[style.offer_prompt]["content"] in offering
    assert others and not any(text in told for text in others for told in (in_set, offering))


def test_what_comes_after_a_set_is_told_only_once_one_has_finished():
    after = PROMPTS["mani_after_set"]["content"]
    assert after not in system_prompt(CONFIG, ctx(), STYLES[STYLE], summary_due=False)
    assert after in facts_for(ctx(), record={"finished": ["abcde"]})
    assert after not in facts_for(ctx()) and after not in facts_for(ctx(), record={"finished": ["abcde"]}, holding=True)


def test_the_step_the_last_reply_judged_is_handed_back_by_its_place_and_name():
    told = facts_for(ctx(), record={"where": "what_it_means"})
    assert "After your last reply you judged the conversation at step 4 of 8: what it means to them" in told
    assert "you judged the conversation" not in facts_for(ctx())


def test_the_facts_give_todays_date_in_their_zone_or_say_it_is_utc():
    """Thanksgiving was on Thursday and Mani asked what the day was like: nothing told it what day it was."""
    from zoneinfo import ZoneInfo

    evening = dt.datetime(2026, 11, 26, 21, 30, tzinfo=ZoneInfo("America/Los_Angeles"))
    assert "Today is Thursday, November 26, 2026, where they are." in facts_for(ctx(), now=evening, zone_known=True)
    utc = evening.astimezone(dt.UTC)
    told = facts_for(ctx(), now=utc, zone_known=False)
    assert "Today is Friday, November 27, 2026 in UTC; their own date may differ." in told
    assert "Today is" not in facts_for(ctx())
