# ABOUTME: What one turn tells the model: the system prompt with the framework guide, and the facts block that says,
# ABOUTME: before the reply is written, what code would refuse, so the reply never offers what the app will not show.

import dataclasses
import datetime as dt
import re
import time
import uuid

import pytest

from mani.chat.facts import (ASKED_FACT, asked_line, CONFUSED_FACT, HELD_FOR_SAFETY, framework_guide, memory, overseer_facts, overseer_prompt,
                             readings_line, route_line, system_prompt, voice_name, writer_facts, writer_prompt)
from mani.chat import record as rec
from mani.chat.pause import ReturnCheck
from mani.db.threads import TurnContext
from mani.models.rows import Prompt, Thread
from mani.prompts.cache import Config
from scripts.seed import PROMPTS_DIR, parse_prompt
from mani.chat.taps import tap_event
from mani.chat.techniques import stages_of
from mani.llm.schema import SmartPrompt
from tests.unit.frameworks import REGISTRY, offered, running

NOW = dt.datetime(2026, 11, 17, tzinfo=dt.UTC)


def config_with(**contents: str) -> Config:
    """The prompts as their files have them, with `contents` in place of the named rows' (underscores for dashes)."""
    changed = {name.replace("_", "-"): content for name, content in contents.items()}
    names = ("mani-chat", "voice-directive", "voice-supportive", "voice-reflective", "overseer")
    return Config(
        prompts={name: Prompt(id=uuid.uuid4(), name=name,
                              content=changed.get(name) or parse_prompt(PROMPTS_DIR / f"{name}.md")["content"])
                 for name in names},
        registry=REGISTRY, loaded_at=time.monotonic(),
    )


CONFIG = config_with()


def ctx(safety: str = "clear") -> TurnContext:
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=NOW, last_message_at=NOW, safety=safety)
    return TurnContext(thread=thread, profile=None, technique=None)


def facts_for(context: TurnContext, *, writer: bool = False, **given) -> str:
    base = dict(record={}, style="directive", running=None, open_offer=None, event=None, wants_title=False,
                return_check=None, answering_return=None, end_check_asked=False, holding=False, person_messages=5)
    return (writer_facts if writer else overseer_facts)(context, CONFIG, **{**base, **given})


def test_no_offer_is_allowed_while_a_safety_worry_is_open():
    assert "You cannot offer a set of questions in this reply" in facts_for(ctx(safety="unsure"))


def test_an_offer_is_allowed_in_a_clear_conversation_with_nothing_open():
    assert "You cannot offer" not in facts_for(ctx())


def test_no_offer_is_allowed_once_its_start_buttons_show_or_after_a_framework_was_finished():
    """At the lead-in the same set may be offered again to keep its buttons (test_the_open_offer_line_says_how_to_answer_
    the_lead_in); once its start buttons show, no offer is allowed."""
    assert "You cannot offer" in facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "You cannot offer" in facts_for(ctx(), record={"finished": ["abcde"]})


def test_a_running_framework_names_the_next_stage_with_its_line_and_the_one_step_rule():
    """The anchors are back and no stage is skipped (muhammad, 2026-11-23), as on main."""
    text = facts_for(ctx(), style="directive", running=running("abcde", "activate"))
    assert 'move to `belief` and say its line: "B is for Belief."' in text and "Never move further than that." in text
    assert "You cannot offer" in text

def test_a_held_turn_never_invites_a_move_a_start_or_an_offer_that_code_would_refuse():
    """A turn held for safety changes no framework state, so neither agent's facts tell it that it may: Mani would say
    the next letter's line while the stored stage stays where it was, and the writer's draft goes out on a held turn
    that is not about safety."""
    for writer in (True, False):
        moving = facts_for(ctx(safety="unsure"), writer=writer, running=running("abcde", "activate"), holding=True)
        assert "move to" not in moving and "set action to stop" not in moving
        assert "The set stays on stage `activate` in this reply: don't say the next stage's line" in moving
        starting = facts_for(ctx(safety="unsure"), writer=writer, open_offer=offered("abcde"), holding=True)
        assert "A clear yes in their words starts it" not in starting
        owed = facts_for(ctx(), writer=writer, holding=True)
        assert "You cannot offer" in owed, "a clear thread still owes the question about a pause"
        for phase in ("feelings_check", "next_step"):
            held = facts_for(ctx(safety="unsure"), writer=writer, running=running("abcde", phase), holding=True)
            assert "set action to finish" not in held and "closing buttons" not in held
            assert "close the conversation" in held


def test_the_notes_are_handed_back_before_the_conversation_never_in_the_facts():
    """A code review, 2026-11-23: notes written as a to-do list, read last, steered the reply past their message."""
    assert "boss, pushover" not in facts_for(ctx(), record={"notes": "boss, pushover"})
    assert memory({"notes": "boss, pushover"}).startswith(
        "What you noted before their latest message (your own notes and guesses, not facts):")
    assert "Your notes: boss, pushover" in memory({"notes": "boss, pushover"})
    assert memory({}) is None


def test_a_walk_through_turn_is_not_told_the_five_steps_follow_its_reply():
    """Show me how: the reply is the walk-through, so the lead-in's line (answer briefly, the steps follow) would
    contradict it. No offer is allowed while it stands open."""
    told = facts_for(ctx(), open_offer=offered("abcde"), event="Walk them through it.", walking_through=True)
    assert "five steps follow your reply" not in told and "Walk them through it." in told
    assert "You cannot offer" in told


FITS = {"id": "r1", "kind": "belief", "text": "I'm not good enough for the role", "quote": "q", "status": "fits",
        "said_back_once": True}
GUESS = {"id": "r2", "kind": "other", "text": "she wants recognition", "quote": "nobody noticed", "status": "guessed",
         "said_back_once": False}


def test_the_readings_line_says_what_fits_and_what_is_still_a_guess():
    line = readings_line([FITS, GUESS], with_ids=False)
    assert "they took this as theirs: the belief that I'm not good enough for the role" in line
    assert 'A guess not yet said back: she wants recognition (it rests on their words: "nobody noticed")' in line
    assert "no yes-or-no question" in line and "Their reasons stay as they gave them" in line and "r1" not in line


def test_the_overseer_sees_the_ids():
    assert "(r2)" in readings_line([FITS, GUESS], with_ids=True)


def test_a_guess_said_back_once_is_named_so():
    line = readings_line([{**GUESS, "said_back_once": True}], with_ids=False)
    assert "Said back once, not taken up: she wants recognition." in line and "not yet said back" not in line


def test_no_readings_means_no_line():
    assert readings_line([], with_ids=False) is None


def test_both_agents_get_the_readings_just_before_the_rejected_line():
    record = {"readings": [FITS], "rejected": [{"reading": "angry", "instead": None}]}
    for writer in (True, False):
        told = facts_for(ctx(), writer=writer, record=record)
        assert told.index("What's underneath") < told.index("Readings they rejected")
        assert told.rstrip().endswith("Never mention these corrections to them.")


def test_the_route_line_no_longer_mentions_the_core():
    assert route_line({"came_for": "the job", "came_for_when": "now"}) == "They came for: the job (it is happening now)."


def test_a_confused_message_tells_both_agents_to_ask_again_plainly():
    for writer in (True, False):
        assert CONFUSED_FACT in facts_for(ctx(), writer=writer, confused=True)
        assert CONFUSED_FACT not in facts_for(ctx(), writer=writer)


def test_the_route_line_hands_back_what_they_came_for_and_when():
    """The client, 2026-11-23: Thanksgiving had not happened yet."""
    route = {"came_for": "being alone on Thanksgiving", "came_for_when": "ahead"}
    told = memory({"route": route})
    assert "They came for: being alone on Thanksgiving (still ahead: it has not happened yet)." in told


def test_a_route_without_what_they_came_for_says_nothing_of_it():
    assert memory({"route": {"came_for": None}}) is None


def test_a_redirection_is_handed_back_before_every_reply():
    record = {"redirected": [{"reading": "her friend's needs", "instead": "Thanksgiving on Thursday"}]}
    for running_set in (None, running("abcde", "dispute")):
        told = facts_for(ctx(), record=record, running=running_set)
        assert ('They told you to leave a subject: "her friend\'s needs" (stay on: Thanksgiving on Thursday). Don\'t '
                "go back to it unless they bring it up themselves.") in told


def test_a_stored_route_with_no_belief_and_nothing_they_came_for_gives_no_route_line():
    """A stored route with neither a belief nor what they came for hands back nothing, whatever else it holds."""
    assert memory({"route": {"goal": "x", "tried": [], "next": "stay"}}) is None
    assert memory({"route": {"came_for": None}}) is None


DISAGREED_LINE = ('Points they disagreed with: "she meant well". Don\'t make the same point again in other words; come '
                  "at it from their side once if it still matters.")


def test_disagreed_points_are_handed_back_outside_a_set():
    assert facts_for(ctx(), record={"disagreed": ["she meant well"]}).count(DISAGREED_LINE) == 1


def test_disagreed_points_are_not_handed_back_inside_a_set():
    """Inside a set, D is where a point is examined: the line would tell Mani to give in there."""
    assert "Points they disagreed with" not in facts_for(ctx(), record={"disagreed": ["she meant well"]},
                                                         running=running("abcde", "dispute"))


def test_rejected_readings_are_the_last_fact():
    record = {"rejected": [{"reading": "angry at her", "instead": "hurt"}, {"reading": "about money", "instead": None}],
              "route": {"goal": None, "where": "moving", "why": "w", "tried": [], "next": "listen"}}
    told = facts_for(ctx(), record=record, event="They tapped Not sure.")
    assert told.rstrip().endswith(
        'Readings they rejected earlier in this conversation: "angry at her" (they said instead: hurt); '
        '"about money". Don\'t bring these back yourself, and build on what they said instead. If they come back to '
        "one in their own words, follow them. Never mention these corrections to them.")


def test_no_rejected_readings_no_line():
    assert "Readings they rejected" not in facts_for(ctx(), record={})


def test_a_record_with_no_route_hands_back_no_route_line():
    """A conversation stored before the route existed reads on: its next turn simply has no route line."""
    assert memory({"notes": "boss"}) == ("What you noted before their latest message (your own notes and guesses, not "
                                         "facts):\nYour notes: boss")


def test_a_settled_answer_to_the_check_after_a_framework_leads_to_the_next_step():
    """The final review, 2026-11-18: the line said to close the set, while code keeps it open."""
    told = facts_for(ctx(), end_check_asked=True)
    assert "begin working out one concrete next step with them" in told and "close the set now" not in told
    assert "how they feel" not in told


def test_the_guide_gives_every_stage_its_purpose():
    guide = framework_guide(REGISTRY)
    for framework in (REGISTRY.get(fid) for fid in REGISTRY.ids):
        for stage in stages_of(framework):
            assert " ".join(framework.stages[stage]["purpose"].split()) in " ".join(guide.split())


def test_every_stage_is_opened_with_its_line():
    """The anchors ("A is for Activating Event.") are said again (muhammad, 2026-11-23)."""
    start = tap_event(SmartPrompt(label="Start ABCDE", technique="abcde"), REGISTRY, offered("abcde", "steps")).fact
    assert '"A is for Activating Event."' in start
    assert '"A is for Activating Event."' in facts_for(ctx(), open_offer=offered("abcde"))
    assert '(its line, already said: "C is for Consequences.")' in facts_for(ctx(), running=running("abcde", "consequence"))

def test_the_running_line_keeps_the_set_a_conversation():
    for stage in ("belief", "effective"):
        text = facts_for(ctx(), running=running("abcde", stage))
        assert ("say it in one short line in your own words and use the reply for what the chat does not hold yet; "
                "check only what they have not already confirmed, and never ask for it again") in text
        assert "stay on this stage as long as they need" in text


def test_the_start_opens_the_first_stage_with_its_line_and_fills_nothing_in():
    told = facts_for(ctx(), open_offer=offered("abcde"))
    assert "open it with its first stage, `activate`" in told and '"A is for Activating Event."' in told
    assert "Never re-check what they already told you" in told and "haven't answered" not in told


def test_the_guide_shows_each_stage_s_client_questions_as_examples():
    """The client's questions reached the model only as a purpose before (2026-11-19): it now sees them as the kind of
    question to write from this person's chat."""
    guide = framework_guide(REGISTRY)
    assert "If a friend told you this about themselves, what would you say to them?" in guide
    assert "only for what the chat doesn't hold" in guide
    assert "never ask in these words" in guide


def test_a_stage_without_example_questions_still_renders():
    guide = framework_guide(REGISTRY)
    painful = next(line for line in guide.splitlines() if line.startswith("- `painful`"))
    assert "never ask in these words" not in painful and "Example questions" not in painful


def test_the_guide_says_when_never_to_offer_each_framework():
    """The lines that protect the person (abuse, a fact that is never reframed, an OCD loop) are the one part of a
    framework the model must know before it offers, not after."""
    guide = framework_guide(REGISTRY)
    assert "Never offer it when:" in guide
    assert "In OCD this checking is the compulsion" in guide
    assert "The event itself is never questioned or reinterpreted as harmless" in guide


def test_the_system_prompt_is_the_shared_prompt_then_their_voice_then_the_guide():
    prompt = system_prompt(CONFIG, ctx(), style="supportive", summary_due=False)
    shared, voice = CONFIG.require("mani-chat").content, CONFIG.require(voice_name("supportive")).content
    assert prompt.startswith(shared + "\n\n" + voice + "\n\n# The sets of questions") and "Answered when:" in prompt
    for other in ("directive", "reflective"):
        assert CONFIG.require(voice_name(other)).content not in prompt


def test_the_writer_prompt_version_covers_the_shared_prompt_and_the_voice():
    """The trace names what the writer ran on: a change to the shared prompt or to their voice changes the version, and
    a change to another style's voice does not."""
    from mani.chat.turn import version_of

    def version(config: Config) -> str:
        return version_of(writer_prompt(config, "supportive"))

    assert version(config_with(mani_chat="another root")) != version(CONFIG)
    assert version(config_with(voice_supportive="another voice")) != version(CONFIG)
    assert version(config_with(voice_directive="another voice")) == version(CONFIG)


def test_the_open_offer_line_says_how_to_answer_the_lead_in():
    """At the lead-in a clear yes starts the set, a clear no declines it, and a reply still deciding offers it again so
    its buttons stay (the client, 2026-11-20); the five steps no longer follow."""
    lead_in = facts_for(ctx(), open_offer=offered("abcde"))
    assert "five steps" not in lead_in and "A clear yes in their words starts it" in lead_in
    assert "set action to offer with framework abcde" in lead_in and "the offer lapses" in lead_in
    assert "You cannot offer" not in lead_in
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "A clear yes in their words starts it" in steps and "action to stop" in steps
    assert "open it with its first stage, `activate`" in steps


def test_the_last_stage_turns_to_a_next_step_or_settles_one_already_agreed():
    """After the new belief the next step comes first; how they feel is asked at the end (muhammad, 2026-11-23). The live
    test of 2026-11-24: a step agreed while still on E goes straight to how they feel."""
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "begin working out one concrete next step with them" in last and "set action to finish" in last
    assert ("If a next step is already agreed with them, settle it in a sentence, ask nothing, and set action to "
            "feelings: the app asks how they feel after the step.") in last


def test_once_how_they_feel_was_asked_the_last_stage_never_offers_the_feelings_move_and_the_step_still_ends_in_it():
    """The record says never to set feelings again, so the last stage does not offer it; the set's own question still
    follows its next step, as code asks it there."""
    asked = {"feelings_asked": True}
    last = facts_for(ctx(), record=asked, running=running("abcde", "effective"))
    assert "If a next step is already agreed with them" not in last and "never set action to feelings again" in last
    assert "begin working out one concrete next step with them" in last
    step = facts_for(ctx(), record=asked, running=running("abcde", "next_step"))
    assert "set action to finish: the app then asks how they feel" in step


def test_no_facts_line_tells_the_writer_to_ask_how_they_feel():
    """The live test of 2026-11-24: the writer asked how they feel on the reply that finished E, with no buttons under
    it, and asked again a reply later. Code asks it, once, with the buttons."""
    states = [dict(), dict(record={"feelings_asked": True}), dict(end_check_asked=True),
              dict(running=running("abcde", "next_step"), next_step_closing=True)]
    for phase in (*stages_of(REGISTRY.get("abcde")), "next_step", "feelings_check", "practical_check"):
        states.append(dict(running=running("abcde", phase)))
        states.append(dict(running=running("abcde", phase), holding=True))
    for writer in (True, False):
        for given in states:
            told = facts_for(ctx(), writer=writer, **given)
            asks = re.findall(r"(\w+ )?\bask how they feel", told, flags=re.IGNORECASE)
            assert all(before == "Never " for before in asks), (given, told)
            assert "How are you feeling" not in told, given


def test_the_next_step_line_asks_for_one_concrete_step_and_leaves_how_they_feel_to_the_app():
    told = facts_for(ctx(), running=running("abcde", "next_step"))
    assert "work out one concrete next step with them" in told and "Never ask how they feel: the app asks it after the step." in told
    assert "settle it in a sentence, ask nothing, and set action to finish: the app then asks how they feel" in told
    assert "You cannot offer" in told


def test_the_reply_the_next_step_closes_under_is_told_so():
    """Code ends the next step on their fourth message there; the reply above the feeling buttons must know."""
    told = facts_for(ctx(), running=running("abcde", "next_step"), next_step_closing=True)
    assert "This reply closes the next step" in told and "the app then asks how they feel" in told
    assert "This reply closes" not in facts_for(ctx(), running=running("abcde", "next_step"))


def test_the_answer_to_how_they_feel_closes_only_when_nothing_is_left_open():
    """The client, 2026-11-23: "About her stronger. About Thanksgiving really scared" was not picked up."""
    told = facts_for(ctx(), running=running("abcde", "feelings_check"))
    assert "they answered how they feel now" in told
    assert "say what has improved and what is still open, and pick that up with them" in told
    assert "ask nothing, and set action to finish: the closing buttons follow" in told


def test_a_held_feelings_check_promises_no_close():
    """The final review, 2026-11-18: held for safety, the check's line still said to ask nothing and that code closes."""
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "feelings_check"), holding=True)
    assert "ask nothing" not in held and "closing buttons" not in held
    assert "ABCDE is done and they were asked how they feel now." in held and "you asked how they feel" not in held


def test_a_held_next_step_settles_nothing():
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "next_step"), holding=True)
    assert "don't settle it or close the conversation" in held and "work out one" not in held


def test_no_offer_is_allowed_before_their_third_message():
    assert "You cannot offer" in facts_for(ctx(), person_messages=2)
    assert "You cannot offer" not in facts_for(ctx(), person_messages=3)


def test_the_reply_is_told_how_any_conversation_closes_while_no_set_runs():
    told = facts_for(ctx())
    assert "When they are done, or the conversation has reached its end" in told and "Never set finish on a reply that asks" in told
    assert "When they are done" not in facts_for(ctx(), running=running("abcde", "belief"))


def test_a_set_left_is_told_as_left_and_never_offered_again():
    told = facts_for(ctx(), record={"left": ["abcde"]})
    assert "You left abcde part-way because it did not fit. Never offer a set again." in told and "You cannot offer" in told
    assert "declined" not in told


def test_the_feelings_question_once_asked_is_never_asked_again():
    assert "You have asked how they feel now in this conversation; never set action to feelings again." in facts_for(
        ctx(), record={"feelings_asked": True})


@pytest.mark.parametrize("style", ["directive", "supportive", "reflective"])
def test_no_style_asks_whether_they_want_one_practical_thing(style):
    last = facts_for(ctx(), style=style, running=running("abcde", "effective"))
    assert "begin working out one concrete next step" in last and "practical thing" not in last
    answer = facts_for(ctx(), style=style, running=running("abcde", "feelings_check"))
    assert "practical thing" not in answer and "Yes and No" not in answer
    safety = facts_for(ctx(), style=style, running=running("abcde", "effective"), end_check_asked=True)
    assert "begin working out one concrete next step with them in their situation" in safety


def test_a_set_stored_at_the_old_practical_phase_is_told_it_is_done_and_no_stage_line():
    told = facts_for(ctx(), running=running("abcde", "practical_check"))
    assert "is done. Answer what they said warmly in a sentence or two, ask nothing, and set action to finish." in told
    assert "You are on stage" not in told


def test_a_held_set_at_the_old_practical_phase_promises_no_close():
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "practical_check"), holding=True)
    assert "The set stays open in this reply: follow what they say, and don't close the conversation." in held
    assert "set action to finish" not in held and "ask nothing" not in held


def test_b_says_back_the_belief_that_fits():
    """The live Reflective chat, 2026-11-23: B asked "what were you telling yourself?" after they had said it."""
    told = facts_for(ctx(), record={"readings": [FITS]}, running=running("abcde", "belief"))
    assert "I'm not good enough for the role" in told and "never ask what they tell themselves again" in told
    assert "never ask what they tell themselves" in facts_for(ctx(), record={"readings": [FITS]},
                                                              running=running("thought_reframe", "thought"))


def test_the_move_into_the_belief_stage_carries_the_belief_that_fits():
    """The live Directive chat, 2026-11-23: the reply that moved from A to B asked "what were you telling yourself?"."""
    record = {"readings": [FITS]}
    told = facts_for(ctx(), record=record, running=running("abcde", "activate"))
    assert ("That stage's answer is already held: the belief, as they took it: \"I'm not good enough for the role\". "
            "When you move there, say it back in one short line and ask only for what is missing") in told
    assert "That stage's answer is already held" not in facts_for(
        ctx(), record={"readings": [{**FITS, "status": "guessed"}]}, running=running("abcde", "activate"))
    assert "That stage's answer is already held" not in facts_for(ctx(), record=record,
                                                                  running=running("abcde", "belief"))


def test_a_guess_is_never_said_back_as_bs_answer():
    guess = {**FITS, "status": "guessed", "said_back_once": False}
    assert "already told you this stage's answer" not in facts_for(ctx(), record={"readings": [guess]},
                                                                     running=running("abcde", "belief"))
    assert "already told you this stage's answer" not in facts_for(ctx(), record={"readings": [FITS]},
                                                                     running=running("abcde", "consequence"))


def test_the_writer_is_told_nothing_about_safety():
    """The overseer owns safety: a thread with a worry open, a return check owed, the end check asked, a held set and a
    recent crisis gives the writer none of it."""
    context = dataclasses.replace(ctx(safety="unsure"), recent_crisis=True)
    given = dict(running=running("abcde", "activate"), holding=True, end_check_asked=True,
                 return_check=ReturnCheck(pause_id=uuid.uuid4(), kind="paused_thread", reason="the pills"))
    written = facts_for(context, writer=True, **given)
    for word in ("safety", "paused", "Go gently"):
        assert word not in written
    assert "The set stays on stage `activate` in this reply" in written and "move to `belief`" not in written
    overseen = facts_for(context, **given)
    assert "Their chat was paused earlier because of a safety worry (the pills)" in overseen
    assert "The set stays on stage `activate` in this reply" in overseen and HELD_FOR_SAFETY in overseen


def test_the_overseer_alone_is_told_when_mani_already_asked_about_the_open_worry():
    """An answer that leaves an asked worry open is held as danger, so code sends the overseer's `safety_text`: it must
    know to write one."""
    asked = {rec.ASKED_ABOUT: "themselves"}
    assert ASKED_FACT in facts_for(ctx(safety="unsure"), record=asked)
    assert ASKED_FACT not in facts_for(ctx(safety="unsure"))
    assert "asked them what they meant" not in facts_for(ctx(safety="unsure"), writer=True, record=asked)


def test_a_belief_that_fits_still_reaches_the_writers_stage_line():
    told = facts_for(ctx(), writer=True, record={"readings": [FITS]}, running=running("abcde", "belief"))
    assert "They already told you this stage's answer: the belief, as they took it" in told


def test_the_overseer_is_told_when_the_help_line_has_been_said_and_the_writer_never():
    said = {rec.HELP_LINE_SAID: True}
    line = "The help line has been said for this worry; don't give `safety_line` again."
    assert line in facts_for(ctx(safety="unsure"), record=said)
    assert line not in facts_for(ctx(safety="unsure"))
    assert "help line" not in facts_for(ctx(safety="unsure"), writer=True, record=said)


def test_the_overseer_prompt_is_its_instructions_then_the_guide_and_the_summary_only_when_due():
    prompt = overseer_prompt(CONFIG, ctx(), summary_due=False)
    assert prompt.startswith(CONFIG.require("overseer").content[:200]) and "Answered when:" in prompt


def test_the_questions_already_asked_are_numbered_oldest_first():
    line = asked_line(["What happened between you two?", "What did you say?"])
    assert line.startswith("Questions you have already asked them, oldest first")
    assert '1. "What happened between you two?"' in line and '2. "What did you say?"' in line


def test_no_questions_asked_gives_no_line():
    assert asked_line([]) is None
