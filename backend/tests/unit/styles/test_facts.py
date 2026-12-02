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
from mani.models.rows import Exercise, Prompt, Thread
from mani.prompts.cache import Config
from scripts.seed import PROMPTS_DIR, STYLE_PROMPTS_DIR, parse_prompt
from tests.unit.framework.frameworks import REGISTRY, offered, running

NOW = dt.datetime(2026, 11, 17, tzinfo=dt.UTC)
PROMPTS = {name: parse_prompt(PROMPTS_DIR / file) for name, file in (
               ("mani", "mani.md"), ("mani_set", "set.md"), ("mani_offer", "offer.md"), ("mani_after_set", "after.md"),
               ("mani_distress", "distress.md"))}
PROMPTS |= {name: parse_prompt(STYLE_PROMPTS_DIR / f"{s.value}{suffix}.md") for s in STYLES.values()
            for name, suffix in ((s.prompt, ""), (s.set_prompt, "-set"), (s.offer_prompt, "-offer"),
                                 (s.after_prompt, "-after"))}
MANI = PROMPTS["mani"]
CONFIG = Config(
    prompts={name: Prompt(id=uuid.uuid4(), name=name, content=p["content"]) for name, p in PROMPTS.items()},
    registry=REGISTRY, loaded_at=time.monotonic(),
    library=(Exercise(id=uuid.uuid4(), title="Strengthening Your Confidence", type="Meditation",
                      category="BuildingHabits", audio_path="a.mp3"),),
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
    record = {"questions": [{"q": "What does a normal week look like?", "intent": "problem"},
                            {"q": "", "intent": "none"},
                            {"q": "What comes up when you picture saying no?", "intent": "impact"}]}
    text = facts_for(ctx(), record=record)
    assert ('[problem] "What does a normal week look like?"; [impact] "What comes up when you picture saying no?"'
            in text) and "Your last reply ended on a question." in text and "possibilities" not in text
    assert "[problem]" not in facts_for(ctx(), record=record, running=running("abcde", "activate"))


def test_a_run_of_questions_is_no_sign_to_stop_asking():
    """muhammad, 2026-12-01: the client's chats work a problem with a question in most replies, each after a read of
    the situation, so a run of questions no longer turns the next reply into a list of possibilities."""
    asked = {"q": "What have you tried?", "intent": "tried"}
    told = facts_for(ctx(), record={"questions": [asked] * 5})
    assert "Your last 5 replies each ended on a question." in told
    assert "possibilities" not in told and "Don't ask another open question" not in told


def test_a_settled_answer_to_the_safety_question_after_a_framework_goes_on_to_what_they_can_do():
    told = facts_for(ctx(), end_check_asked=True)
    assert "go on to what they can do now" in told and "close the set now" not in told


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


def test_after_a_framework_a_run_of_questions_is_no_sign_to_stop_asking():
    """The practical steps after a framework each end on a question, so the run nudge would cut them short."""
    asked = [{"q": f"Question {n}?", "intent": "goal"} for n in range(4)]
    after = facts_for(ctx(), record={"finished": ["abcde"], "questions": asked})
    assert "Question 3?" in after and "Don't ask another open question" not in after


def test_the_close_after_a_framework_says_where_it_stands_and_lists_the_library_only_for_a_conclusion():
    """The appendix: how they feel is asked once the plan is set, and the conclusion names one Library resource."""
    after = {"finished": ["abcde"]}
    fresh = facts_for(ctx(), record=after)
    assert "You have not asked how they feel" in fresh and "Strengthening Your Confidence" not in fresh
    asked = facts_for(ctx(), record={**after, "close": "asked"})
    assert "this message answers it" in asked
    assert "Strengthening Your Confidence (Meditation, BuildingHabits)" in asked
    concluded = facts_for(ctx(), record={**after, "close": "concluded"})
    assert "Never conclude again" in concluded and "Strengthening Your Confidence" not in concluded


def test_the_open_offer_line_says_which_step_is_showing():
    """At the lead-in a clear yes begins it at once, as Try it does (the appendix, 2026-12-01), and anything else gets
    the reply and then the five steps; after the steps, a clear yes starts it and a clear no declines it."""
    lead_in = facts_for(ctx(), open_offer=offered("abcde"))
    assert "five steps follow your reply" in lead_in and "A clear yes in their words begins it at once" in lead_in
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "A clear yes in their words starts it" in steps and "action to stop" in steps
    assert "from the whole story to one moment" in steps


def test_the_last_stage_ends_the_framework_with_finish_or_check():
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "set action to finish" in last and "to check when you ask how they feel now" in last


def test_a_turn_held_for_safety_after_a_framework_is_told_nothing_about_the_close():
    held = facts_for(ctx(safety="unsure"), record={"finished": ["abcde"], "close": "asked"}, holding=True)
    assert "how they feel" not in held and "conclude" not in held and "safety" in held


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
               said(MessageRole.USER, "Tell me more", tapped="Tell me more"), said(MessageRole.MANI, "...")]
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
    own = PROMPTS[STYLES[STYLE].after_prompt]["content"]
    assert own in facts_for(ctx(), record={"finished": ["abcde"]}, style=STYLES[STYLE])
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


def test_after_a_list_of_possibilities_the_next_reply_is_told_to_ask_something_concrete_and_a_list_never_counts_as_a_run():
    """The friend chat: 'all of them' to a list got a longer list, every turn, because the list reply itself ended on a
    question and so kept the run going."""
    asked = {"q": "What happened?", "intent": "problem"}
    listed = {"q": "Which is closest?", "intent": "impact", "move": "possibilities"}
    told = facts_for(ctx(), record={"questions": [asked, asked, asked, listed]})
    assert "Your last reply offered possibilities. Offer no list now" in told and 'even "all of them" or "yes"' in told
    assert "the next thing you need" in told and "Don't ask another open question" not in told
    after = facts_for(ctx(), record={"questions": [listed, asked]})
    assert "Your last reply ended on a question." in after and "offered possibilities" not in after


def test_after_a_reading_the_next_reply_gives_no_new_reading_and_a_question_off_their_words_is_named():
    reading = {"q": "", "intent": "none", "move": "push"}
    assert "Give no new reading now" in facts_for(ctx(), record={"questions": [reading]})
    off = {"q": "Why?", "intent": "impact", "off": True}
    assert "did not rest on their own words" in facts_for(ctx(), record={"questions": [off]})
    assert "did not rest on their own words" not in facts_for(ctx(), record={"questions": [{"q": "Why?", "intent": "x"}]})


def test_the_distress_rules_are_sent_only_while_the_last_reply_judged_them_in_a_heavy_state():
    """2026-12-01: the client's Safety chats never offer a framework and give one small human step, so those rules ride
    with the facts for that moment only, and the offer rules and the offer itself step aside while it holds."""
    rules = PROMPTS["mani_distress"]["content"]
    flagged = facts_for(ctx(), record={"distress": True})
    assert rules in flagged and PROMPTS["mani_offer"]["content"] not in flagged and "You cannot offer" in flagged
    clear = facts_for(ctx())
    assert rules not in clear and PROMPTS["mani_offer"]["content"] in clear
    assert rules not in facts_for(ctx(safety="unsure"), record={"distress": True}, holding=True)


def test_a_reply_that_judges_them_in_a_heavy_state_marks_the_record_and_a_later_one_clears_it():
    from mani.chat.thread import record as rec

    marked = rec.with_distress({"notes": "n"}, True)
    assert rec.distress(marked) and marked["notes"] == "n"
    assert not rec.distress(rec.with_distress(marked, False)) and "distress" not in rec.with_distress(marked, False)
