# ABOUTME: What one turn tells the model: the system prompt with the framework guide, and the facts block that says,
# ABOUTME: before the reply is written, what code would refuse, so the reply never offers what the app will not show.

import dataclasses
import datetime as dt
import functools
import time
import uuid

from mani.chat import facts as facts_module, phase, record as rec
from mani.chat.facts import (
    BELIEF_AFTER_KEEP_CHATTING, BELIEF_RETURNS, ON_ASK, PLAN_WAITING, SAFETY, SAFETY_TRACK_LINE, STAY_WITH_ANSWER, STEPPED_BACK, facts, framework_guide, offerable,
    prompt_phase, system_prompt,
)
from mani.chat.questions import sentences
from mani.chat.safety import State
from mani.db.threads import TurnContext
from mani.models.rows import Profile, Prompt, TechniqueTried, Thread, ThreadSummary
from mani.prompts import cache, composer
from mani.prompts.cache import REQUIRED_PROMPTS, Config
from scripts.seed import PROMPTS_DIR, parse_prompt
from tests.unit.frameworks import REGISTRY, offered, running

NOW = dt.datetime(2026, 11, 17, tzinfo=dt.UTC)
CONFIG = Config(prompts={}, registry=REGISTRY, loaded_at=time.monotonic())
STYLES = ("directive", "reflective", "supportive")
EVERY_PHASE = (phase.UNDERSTAND, phase.OFFER, phase.EXPLAIN, phase.FRAMEWORK, phase.FEELINGS, phase.PRACTICAL,
               phase.EFFECTIVENESS, phase.CONCLUSION, phase.AFTER, SAFETY)


@functools.cache
def seeded() -> Config:
    """The configuration with every prompt a turn requires, read from the files the seed loads."""
    rows = {name: parse_prompt(PROMPTS_DIR / f"{name}.md") for name in REQUIRED_PROMPTS}
    return dataclasses.replace(CONFIG, prompts={
        name: Prompt(id=uuid.uuid4(), name=name, content=row["content"]) for name, row in rows.items()})


def ctx(safety: str = "clear") -> TurnContext:
    thread = Thread(id=uuid.uuid4(), user_id=uuid.uuid4(), created_at=NOW, last_message_at=NOW, safety=safety)
    return TurnContext(thread=thread, profile=None, technique=None)


FACT_ARGS = dict(record={}, style="supportive", running=None, open_offer=None, event=None, wants_title=False,
                 return_check=None, answering_return=None, holding=False, person_messages=5,
                 state=State.CLEAR)


def facts_for(context: TurnContext, **given) -> str:
    return facts(context, CONFIG, **{**FACT_ARGS, "state": State(context.thread.safety), **given})


def test_no_offer_is_allowed_while_a_safety_worry_is_open():
    assert "You cannot offer a set of questions in this reply" in facts_for(ctx(safety="unsure"))


def test_an_offer_is_allowed_in_a_clear_conversation_with_nothing_open():
    assert "You cannot offer" not in facts_for(ctx())


def test_no_offer_is_allowed_while_one_is_open_or_after_a_framework_was_finished():
    assert "You cannot offer" in facts_for(ctx(), open_offer=offered("abcde"))
    assert "You cannot offer" in facts_for(ctx(), record={"finished": ["abcde"]})


def test_a_running_framework_names_the_next_stage_line_and_the_one_step_rule():
    text = facts_for(ctx(), style="directive", running=running("abcde", "activate"))
    assert '"B is for Belief."' in text and "Never move further than that." in text
    assert "never push on through the steps left" in text and "set action to finish" in text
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


REQUEST = {"pending_request": "how to say it without being that person"}


def test_a_request_not_yet_given_is_given_in_this_reply_once_the_offer_is_behind_them():
    made = {**REQUEST, "offer_made": True, "set_aside": True}
    for told in (facts_for(ctx(), record=made), facts_for(ctx(), record={**REQUEST, "phase": "practical"})):
        assert "not fully given yet: how to say it without being that person. Give it in this reply" in told
        assert "waits" not in told


def test_practical_help_they_asked_for_before_the_offer_is_given_and_the_framework_is_still_introduced():
    """Lolly, 2026-12-12: asking for help "should not disqualify them from being offered a framework". Manasa,
    2026-12-13: MANI responds to the request when it has enough context, and the invitation is not a prerequisite
    for that help."""
    told = facts_for(ctx(), record=REQUEST)
    assert "not fully given yet: how to say it without being that person. Give it in this reply" in told
    assert "waits until the framework was offered" not in told
    assert "is given when you know enough for it to fit them, and the framework is still introduced afterwards" in told


def test_practical_help_they_asked_for_waits_while_the_framework_runs_and_comes_first_when_the_options_begin():
    """The rent chat of 2026-12-08: asked for the words to say before the offer, Mani wrote a script at A, C and E,
    because the facts said to give it "wherever the conversation is". Practical steps belong to the practical phase
    (muhammad, 2026-12-08)."""
    tapped = facts_for(ctx(), record=REQUEST, open_offer=offered("abcde"), starting=True)
    for told in (tapped, *(facts_for(ctx(), record=REQUEST, running=running("abcde", stage))
                           for stage in ("activate", "belief", "consequence", "dispute", "effective", "feelings"))):
        assert "not fully given yet: how to say it without being that person." in told
        assert "Give it in this reply" not in told and "wherever the conversation is" not in told
        assert "never give it inside the framework" in told and "keep it in request_open" in told
        assert "in the reply that begins the practical options, first" in told
        assert "Anything else they asked for" in told and "is given in this reply" in told


def test_a_typed_yes_to_the_offer_makes_practical_help_wait_too():
    typed = facts_for(ctx(), record=REQUEST, open_offer=offered("abcde"))
    assert "Give it in this reply" in typed and "If this reply starts the framework" in typed
    assert "keep it in request_open" in typed


def test_a_turn_held_for_safety_is_told_of_no_request():
    assert "not fully given yet" not in facts_for(ctx(safety="unsure"), record=REQUEST, holding=True)


def test_the_notes_from_the_last_turn_are_handed_back():
    assert "Your notes from your last turn: boss, pushover" in facts_for(ctx(), record={"notes": "boss, pushover"})


def test_the_people_and_events_kept_are_handed_back_with_their_relation_and_when():
    record = {"people": [{"called": "Sam", "relation": "unsaid", "told": "stopped calling"}],
              "events": [{"what": "Thanksgiving alone this Thursday", "when": "upcoming"}]}
    text = facts_for(ctx(), record=record)
    assert "Sam (unsaid): stopped calling" in text and "[upcoming] Thanksgiving alone this Thursday" in text
    assert "people they spoke of" not in facts_for(ctx()) and "[upcoming]" not in facts_for(ctx())


def reply(q: str = "", intent: str = "none", *, open_chat: bool = True, move: str = "reflect", gist: str = "",
          opens: str = "") -> dict:
    return {"q": q, "intent": intent, "open_chat": open_chat, "move": move, "gist": gist, "opens": opens}


def test_each_question_asked_is_told_with_what_it_was_for_in_the_chat_and_in_a_set():
    record = {"replies": [reply("What does a normal week look like?", "situation"), reply(),
                          reply("What happened?", "activate", open_chat=False)]}
    listed = '[situation] "What does a normal week look like?"; [activate] "What happened?"'
    assert listed in facts_for(ctx(), record=record)
    assert listed in facts_for(ctx(), record=record, running=running("abcde", "belief"))


def test_an_answered_question_is_told_as_already_answered():
    record = {"replies": [{**reply("What did he say?", "situation"), "answer": "said I'm lazy"}]}
    assert '[situation] "What did he say?" (already answered: "said I\'m lazy")' in facts_for(ctx(), record=record)


def test_after_the_conclusion_three_replies_in_a_row_that_asked_tell_the_next_to_give_something_instead():
    asked = reply("Why?", "feeling")
    after = {"phase": "after", "concluded": True}
    assert "Your last 3 replies each ended on a question" in facts_for(ctx(), record={**after, "replies": [asked] * 3})
    assert "ended on a question" not in facts_for(ctx(), record={**after, "replies": [asked, reply(), asked]})
    # Directive always asks (muhammad, 2026-12-08), so a run of questions is never held against it.
    assert "ended on a question" not in facts_for(ctx(), style="directive", record={**after, "replies": [asked] * 3})


def test_while_the_conversation_works_through_her_phases_a_run_of_questions_is_never_held_against_the_next():
    """The second Supportive work chat (2026-12-03): from its fourth reply Mani was told to "give them something and
    ask nothing", gave advice in understand, and its seventh reply asked nothing and left them nowhere. Her benchmark
    asks one purposeful question in every reply of phases 1 and 4."""
    asked = [reply("Why?", "feeling")] * 6
    for phase_now in ("understand", "practical"):
        assert "ended on a question" not in facts_for(ctx(), record={"phase": phase_now, "replies": asked}), phase_now


def test_a_move_to_steps_that_code_refused_is_told_to_the_next_reply_with_what_comes_first():
    """The same chat: the model signalled ready_for_steps on five turns, code refused each in silence, and the model
    gave the steps in its text anyway."""
    told = facts_for(ctx(), record={"phase": "understand", "steps_refused": True})
    assert "no steps or advice yet" in told and "what they want" in told
    assert "no steps or advice yet" not in facts_for(ctx(), record={"phase": "understand"})
    assert "no steps or advice yet" not in facts_for(ctx(), record={"phase": "practical", "steps_refused": True})


def test_the_acknowledgement_is_its_own_part_of_the_reply_and_what_must_be_said_back_stays_in_the_text():
    """Lolly, 2026-12-11: the summaries were long and repeated her on every reply. The prompt sends the line that
    shows Mani heard them to its own field, which code shows or hides, and keeps what the instructions require Mani
    to say back in the text."""
    for style in STYLES:
        prompt = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=phase.UNDERSTAND, may_offer=False)
        assert "goes in `acknowledgement`, never in `text`" in prompt, style
        assert "your text and your question read complete without it" in prompt, style
        assert "is not an acknowledgement and goes in `text`" in prompt, style
        # Two lines that mattered were hidden with the acknowledgement on 2026-12-11: a condolence for a father's
        # death and the answer to "I'm nobody in that family" inside the framework. What they want before an offer
        # is not said back: it opened the invitation by repeating their last message (Manasa, 2026-12-15: the
        # invitation is concise and on the central belief).
        assert "want before an offer" not in prompt, style
        assert "name it in `question.heavy` and answer it in `acknowledgement`, which is then always shown" in prompt, style


def test_a_set_s_questions_neither_count_toward_nor_are_told_the_open_chat_run():
    in_set = reply("What happened?", "activate", open_chat=False)
    assert "ended on a question" not in facts_for(ctx(), record={"replies": [in_set] * 3})
    asked = {"phase": "after", "concluded": True, "replies": [reply("Why?", "feeling")] * 3}
    assert "ended on a question" not in facts_for(ctx(), record=asked, running=running("abcde", "activate"))


def test_only_the_recent_replies_tell_what_they_gave_and_how_they_opened():
    kept = [reply(move="reassure", gist=f"gist {i}", opens=f"opener {i}") for i in range(10)]
    text = facts_for(ctx(), record={"replies": kept})
    assert "reassure: gist 4; reassure: gist 5" in text and "gist 3" not in text
    assert 'opened with: "opener 6"; "opener 7"; "opener 8"; "opener 9"' in text and "opener 5" not in text


def test_a_feeling_word_the_acknowledgements_keep_using_is_told_back_and_not_used_again():
    """Manasa, 2026-12-15, on a Supportive chat: "painful" in reply after reply felt formulaic; warmth comes through
    understanding and delivery, not by characterizing their experience again. The wording rule alone was not
    followed (2026-12-11), so the reply's own report of the word it used is told back by code."""
    entry = dict(question="", intent="none", open_chat=True, move="reflect", gist="", text="Okay.")
    record = {}
    for word in ("Painful", "", "painful", "humiliating"):
        record = rec.with_reply(record, **entry, feeling=word)
    assert [e.get("feeling") for e in rec.replies(record)] == ["painful", None, "painful", "humiliating"]
    told = facts_for(ctx(), record=record)
    assert ('Your acknowledgements so far called their experience: "painful", "painful", "humiliating". This one '
            "does not characterize it again: show what you understood about them instead.") in told
    once = rec.with_reply({}, **entry, feeling="hard")
    assert "called their experience" not in facts_for(ctx(), record=once)
    supportive = seeded().require("style_supportive").content
    assert ("Its warmth is in what you understood, not in a word for how their experience feels: use one rarely, "
            "and never one you used before.") in supportive


def test_the_guide_lists_every_stage_line_of_every_active_framework():
    guide = framework_guide(REGISTRY)
    for line in ("A is for Activating Event.", "E is for Effective New Belief."):
        assert line in guide


def test_the_guide_says_when_never_to_offer_each_framework():
    """The lines that protect the person (abuse or danger that is never questioned) are the one part of a framework
    the model must know before it offers, not after."""
    guide = framework_guide(REGISTRY)
    assert "Never offer it when:" in guide
    assert "The event itself is never questioned or reinterpreted as harmless" in guide


def test_the_directive_prompt_in_practical_holds_its_examples_and_job_and_nothing_of_another_style_or_phase():
    config = seeded()
    prompt = system_prompt(config, ctx(), summary_due=False, style="directive", phase=phase.PRACTICAL, may_offer=False)
    directive, phases = config.require("style_directive").content, config.require("phases").content
    assert prompt.startswith(config.require("mani").content)
    assert composer.preamble(directive) in prompt
    assert composer.section(directive, "practical") in prompt and composer.section(phases, "practical") in prompt
    assert composer.preamble(config.require("style_reflective").content) not in prompt
    for other in ("understand", "offer", "abcde", "conclusion", "safety"):
        assert composer.section(directive, other) not in prompt, other
    for other in ("understand", "framework", "effectiveness", "conclusion", "safety"):
        assert composer.section(phases, other) not in prompt, other


def test_the_reply_that_ends_the_framework_and_begins_the_options_is_given_the_practical_rules():
    """The live replay of manasa's workplace chat (2026-12-04): "Yeah, I'm still stuck on how to bring up the report"
    at the last stage got one script, as her chat had. That reply ends the framework and begins the options, and it
    was written with the framework's rules alone, which never say to set out two or three approaches together."""
    config = seeded()
    practical = composer.section(config.require("phases").content, "practical")
    last = system_prompt(config, ctx(), summary_due=False, style="reflective", phase=phase.FRAMEWORK, may_offer=False,
                         opens=phase.PRACTICAL)
    assert practical in last and "set out two or three different approaches together in one reply" in last
    assert composer.section(config.require("phases").content, "framework") in last, "the stage's own rules stay"
    earlier = system_prompt(config, ctx(), summary_due=False, style="reflective", phase=phase.FRAMEWORK, may_offer=False)
    assert practical not in earlier
    assert facts_module.opens_practical(REGISTRY, running("abcde", "effective"))
    assert facts_module.opens_practical(REGISTRY, running("abcde", "feelings_check"))
    assert not facts_module.opens_practical(REGISTRY, running("abcde", "dispute"))
    assert not facts_module.opens_practical(REGISTRY, None)


STAGE_LIST = "Stages, in order:"
FITS = ("It fits when:", "Never offer it when:", "reinterpreted as harmless")


def test_the_framework_stages_come_only_while_the_framework_is_offered_or_running():
    for now, shown in ((phase.UNDERSTAND, False), (phase.PRACTICAL, False), (SAFETY, False), (phase.OFFER, True),
                       (phase.EXPLAIN, True), (phase.FRAMEWORK, True), (phase.FEELINGS, True)):
        prompt = system_prompt(seeded(), ctx(), summary_due=False, style="supportive", phase=now, may_offer=False)
        assert (STAGE_LIST in prompt) is shown, now


def test_when_it_fits_and_when_never_to_offer_it_reach_every_reply_that_may_offer_and_no_other():
    """The offer is written in understand, or after the conclusion once they ask, so the never-offer lines (abuse among them) must
    be there; code does not check them. A held turn and a running set may not offer (`offerable`)."""
    may = bool(offerable_for())
    held, running_set = bool(offerable_for(holding=True)), bool(offerable_for(running=running("abcde", "belief")))
    for now, may_offer, shown in ((phase.UNDERSTAND, may, True), (phase.AFTER, may, True),
                                  (phase.UNDERSTAND, False, False), (SAFETY, held, False),
                                  (phase.FRAMEWORK, running_set, False), (phase.OFFER, False, True)):
        prompt = system_prompt(seeded(), ctx(), summary_due=False, style="directive", phase=now, may_offer=may_offer)
        assert all((line in prompt) is shown for line in FITS), (now, may_offer)
    understand = system_prompt(seeded(), ctx(), summary_due=False, style="directive", phase=phase.UNDERSTAND,
                               may_offer=True)
    assert STAGE_LIST not in understand


def test_the_stage_line_is_never_written_as_a_heading():
    """Kept until Lolly says which form is the standard (retired-decisions M25, question A5)."""
    for style in STYLES:
        prompt = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=phase.FRAMEWORK, may_offer=False)
        assert "never as a heading" in prompt


# The longest summary the summarizer writes: its 500-token ceiling, about 2,000 characters.
LONGEST_SUMMARY = ("The user is dealing with a manager who hands out work at the last minute and dismisses their "
                   "concerns. " * 20)[:2000]


# Raised from 24,000 for the rules of 2026-12-08; the repetition found that day was about 340 characters (muhammad).
# 27,200 holds D's further question when they say nothing challenges the belief (muhammad, 2026-12-09).
PROMPT_BUDGET = 31_300
# The reply that ends the framework and begins the options is written with the framework's rules and the practical
# phase's together: one reply in a conversation (muhammad agreed the ceiling, 2026-12-04). It rises with
# PROMPT_BUDGET, since it carries the same framework rules.
ENDING_REPLY_BUDGET = PROMPT_BUDGET + 2_650


def test_no_system_prompt_outgrows_its_budget():
    """A model follows only part of a long prompt (journal, 2026-11-25: one of 56,000 characters). The budget leaves
    room to say a rule plainly, never to shorten one until it is hard to read (muhammad, 2026-12-03). Measured with
    the most a long conversation adds: the person, and a summary at the summarizer's ceiling with what was tried."""
    thread = ctx().thread
    known = dataclasses.replace(
        ctx(), profile=Profile(user_id=uuid.uuid4(), nickname="Sam", topics=["work", "sleep"]),
        summary=ThreadSummary(thread_id=thread.id, user_id=thread.user_id, summary=LONGEST_SUMMARY,
                              techniques_tried=[TechniqueTried(name="abcde", helpful=False)]))
    for style in STYLES:
        for now in EVERY_PHASE:
            # Measured with the guide's fit lines too: an ask brings the framework back in a phase after a set.
            # And with each framework offered or running, since the guide and the exchanges are that framework's.
            for may_offer in (False, True):
                for framework in (REGISTRY.ids if now in facts_module.WITH_GUIDE else (None,)):
                    prompt = system_prompt(seeded(), known, summary_due=True, style=style, phase=now,
                                           may_offer=may_offer, framework=framework)
                    assert len(prompt) < PROMPT_BUDGET, (style, now, may_offer, framework)
        # The one reply that ends the framework and begins the options carries both phases' rules.
        for framework in REGISTRY.ids:
            ending = system_prompt(seeded(), known, summary_due=True, style=style, phase=phase.FRAMEWORK,
                                   may_offer=False, opens=phase.PRACTICAL, framework=framework)
            assert len(ending) < ENDING_REPLY_BUDGET, (style, framework)


def test_a_framework_offered_or_running_is_the_only_one_the_prompt_carries():
    """Lolly, 2026-12-12: MANI considers Thought Reframe when ABCDE is unsuitable. Before an offer the reply reads
    when each one fits; once one is offered or running, the other's stages and her exchanges inside ABCDE would only
    put the wrong stage lines in front of the model."""
    for style in STYLES:
        choosing = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=phase.UNDERSTAND, may_offer=True)
        assert "## ABCDE (id: abcde)" in choosing and "## Thought Reframe (id: thought_reframe)" in choosing
        for now in (phase.OFFER, phase.EXPLAIN, phase.FRAMEWORK, phase.FEELINGS):
            reframe = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=now, may_offer=False,
                                    framework="thought_reframe")
            assert "Step 1 is Identify the Thought." in reframe and "A is for Activating Event." not in reframe
            assert "D is for Dispute." not in reframe, "her exchanges inside ABCDE stay out of Thought Reframe"
        abcde = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=phase.FRAMEWORK, may_offer=False,
                              framework="abcde")
        assert "## Examples (abcde)" in abcde and "Step 1 is Identify the Thought." not in abcde


def test_when_the_offer_is_due_the_reply_is_told_to_introduce_the_framework_with_the_belief_it_recorded():
    """The boss chat rerun (2026-12-13): replies 7 and 9 were told "no steps or advice yet. First ask about them" beside
    the line that lets an offer come, and asked about them both times. Once the offer is due that line is not said."""
    belief = {"belief_shown": "he doesn't seem to be happy with the quality of work", "steps_refused": True}
    due = facts_for(ctx(), record={**belief, "offer_held": 2}, person_messages=6)
    assert ('Their words show a belief or thought a framework can work on: "he doesn\'t seem to be happy with the '
            'quality of work". Introduce the framework in this reply') in due
    assert "no steps or advice yet" not in due and WHEN_IT_FITS not in due
    early = facts_for(ctx(), record=belief, person_messages=1)
    assert NOT_YET in early and "Introduce the framework in this reply" not in early
    carried = ('The belief you recorded from their words so far: "he doesn\'t seem to be happy with the quality of '
               'work". Carry it forward in belief_shown')
    assert carried in early and carried in due, "handed back so a later belief never replaces it for being later"
    assert carried not in facts_for(ctx(), record={**belief, "offer_made": True, "set_aside": True}, person_messages=6)
    none_yet = facts_for(ctx(), record={"steps_refused": True}, person_messages=6)
    assert WHEN_IT_FITS in none_yet and "no steps or advice yet" in none_yet
    for against in ({"unfit_last": True}, {"offer_made": True, "set_aside": True}):
        assert "Introduce the framework in this reply" not in facts_for(ctx(), record={**belief, **against},
                                                                        person_messages=6)
    assert "Introduce the framework in this reply" not in facts_for(ctx(safety="unsure"), record=belief,
                                                                    person_messages=6, state=State.UNSURE)


def test_a_due_offer_is_told_what_mani_does_not_know_yet_to_consider_first():
    """Manasa, 2026-12-15: readiness is what Mani has established, not the number of exchanges. Her Directive chat
    was offered ABCDE at her 2nd message, with what she had tried, how she was responding and what she wanted not
    known. Mani considers these before the framework, recognizing what was already given, as principles that guide
    its judgment: never another mandatory exchange, and no observation required before every invitation."""
    belief = {"belief_shown": "if I were better at my job I'd get both done"}
    considers = "Before you introduce the framework, consider what you do not yet know: "
    introduce = 'get both done". Introduce the framework in this reply, as your phase says, after you take in'
    told = facts_for(ctx(), record={**belief, "areas_unknown": ["tried", "affects", "wants"]}, person_messages=2)
    assert (considers + "what they have tried or how they handled it before; how it is affecting them or how they "
            "are responding; what they want.") in told and introduce not in told
    assert "When knowing it would add to your understanding of them, this reply asks for it" in told
    assert "When it would not, or their latest message gives it, introduce the framework in this reply" in told
    # The question is never taken from the list (three chats of 2026-12-11 passed over "it would mean I'm selfish").
    assert "in one question that starts from what they just said" in told and "never go down these as a list" in told
    assert "An observation of your own belongs in this reply when it helps them see something" in told
    assert "Never ask for something they already told you" in told
    assert "Something new or painful, a correction, frustration with you or help they ask for outright" in told
    known = facts_for(ctx(), record=belief, person_messages=2)
    assert introduce in known and considers not in known
    assert "something heavy" in known and "does it wait for your next reply" in known
    # A Supportive chat of 2026-12-14: the offer waited for "I've lost something that was part of who I was", and the
    # reply asked what she wants, the one thing not asked yet, not about what she had just said.
    assert "this reply then asks the one question their message leads to" in known
    # A Directive chat of 2026-12-14: every reply answered something heavy, so the offer due at her 4th message came
    # at her 9th. After three replies held, something heavy is answered and the framework is still introduced.
    after_three = facts_for(ctx(), record={**belief, "offer_held": 3}, person_messages=8)
    assert "something heavy is answered in your acknowledgement and the framework is still introduced" in after_three
    assert "does it wait for your next reply" not in after_three and considers not in after_three


def test_considering_what_is_unknown_is_never_without_end():
    """The rerun of 2026-12-13: left to itself Mani asked questions on five replies it could have offered on. A reply
    that still had an area to consider is counted apart from one that held a due offer, four times at most; after
    that the reply is told to introduce the framework."""
    assert rec.with_offer_held({"offer_held": 1}, True) == {"offer_held": 2}
    record = {}
    for n in range(1, rec.OFFER_CONSIDERED_MOST + 1):
        record = rec.with_offer_held(record, True, considered=True)
        assert record == {"offer_held": 0, "offer_considered": n}
    assert rec.with_offer_held(record, True, considered=True) == {"offer_held": 1, "offer_considered": 4}
    assert rec.with_offer_held(record, False) == {}
    assert rec.with_areas_unknown({"areas_unknown": ["tried"], "phase": "understand"}, []) == {"phase": "understand"}
    belief = {"belief_shown": "I care about this friendship more than she does", "areas_unknown": ["wants"]}
    assert "consider what you do not yet know" in facts_for(ctx(), record={**belief, "offer_considered": 3},
                                                              person_messages=6)
    used_up = facts_for(ctx(), record={**belief, "offer_considered": 4}, person_messages=7)
    assert "consider what you do not yet know" not in used_up and "Introduce the framework in this reply" in used_up


def test_how_a_due_offer_comes_follows_the_style():
    """Manasa, 2026-12-14: the timing applies in all three styles, Directive progressing more efficiently, Supportive
    allowing space for emotional acknowledgment, Reflective encouraging deeper exploration. 2026-12-15: told to
    introduce it as soon as the belief could be named, Directive offered at her 2nd message; she keeps its
    efficiency by letting one reply do both, an observation and the question toward what is unknown."""
    belief = {"belief_shown": "I care about this friendship more than she does"}

    def told(record):
        return {style: facts_for(ctx(), record=record, person_messages=3, style=style)
                for style in ("directive", "supportive", "reflective")}

    # Told what is unknown, a reply may ask or introduce the framework, and each style's line leaves both open.
    considers = told({**belief, "areas_unknown": ["tried"]})
    assert ("In Directive, one reply can do both: an observation and the question toward what is unknown, so no "
            "reply is spent on one alone.") in considers["directive"]
    assert ("In Supportive, acknowledge what they feel about it first, whether this reply asks or introduces the "
            "framework.") in considers["supportive"]
    assert "In Reflective, the one question may instead deepen what the belief means to them." in considers["reflective"]
    assert "then introduce it" not in "".join(considers.values())
    # Told to introduce it, no style is pointed at a question toward what is unknown: the offer's reply asks nothing.
    due = told(belief)
    assert "In Directive" not in due["directive"] and "toward what is unknown" not in "".join(due.values())
    assert ("In Supportive, acknowledge what they feel about it first, then introduce it in the same "
            "reply.") in due["supportive"]
    assert ("In Reflective, one question that deepens what the belief means to them may come first, once; then "
            "introduce it.") in due["reflective"]


def test_a_framework_that_stopped_for_practical_help_is_named_by_how_its_stage_line_opens():
    stopped = facts_for(ctx(), record={"stopped_at": {"thought_reframe": "painful", "abcde": "consequence"}})
    assert "The framework stopped at Step 2 because" in stopped and "The framework stopped at C because" in stopped


def test_a_belief_they_state_is_said_back_first_in_every_phase():
    """Run 3 (2026-12-09): "maybe its more about her job than about me" came with a yes to a step, outside stage E,
    where the rule then lived, and the reply that gathered the plan never said it. The core says it once, so it
    reaches every phase, and the replies told to say what they now have in one sentence leave room for it."""
    said_back = "say it back in their words before anything else, and add no feeling they did not name"
    for style in STYLES:
        for now in EVERY_PHASE:
            prompt = system_prompt(seeded(), ctx(), summary_due=False, style=style, phase=now, may_offer=False)
            assert prompt.count(said_back) == 1, (style, now)
    gathers = "after any belief of their own they just stated, say"
    assert gathers in system_prompt(seeded(), ctx(), summary_due=False, style="supportive", phase=phase.PRACTICAL,
                                    may_offer=False)
    assert gathers in facts_module.JOBS[phase.EFFECTIVENESS]


def test_the_core_keeps_none_of_the_retired_rules():
    core = seeded().require("mani").content.lower()
    for retired in ("open question only", "it might be that", "never as a yes or no", "technique"):
        assert retired not in core, retired


# Her Phase 1 (appendix, "Standard conversational architecture"), word for word.
HER_THREE = "gather relevant context, understand the emotional impact, and identify the underlying problem"
CHECKLIST = ("problem_clear", "cost_known", "wants_change")
# Decision D5 in force (PORT-STATUS, "In Directive a fear or feeling they name about a choice...").
CONDITIONAL_CHOICE = "A choice they make on a condition is not their decision."


def test_understand_is_her_phase_one_with_nothing_to_tick_off_and_cost_never_a_thing_to_learn():
    """The arc design, 5.2: the live test asked "what does it cost you" three to five turns running while a checklist
    named what was still missing. Cost may be named only in what never to ask; a feeling with no clear cause gets no
    list of things to ask."""
    phases, core = seeded().require("phases").content, seeded().require("mani").content
    understand = composer.section(phases, "understand")
    assert HER_THREE in understand
    # Three chats of 2026-12-11: after "it would mean I'm selfish" the next question was the next thing on the list,
    # and two of the three asked her quoted question word for word. The question comes from what they just said.
    assert "When you ask, ask one question, and take it from what they just said." in understand
    # Manasa, 2026-12-15: one purposeful question is a maximum in all three styles, Directive included; a reply may
    # end on an acknowledgement, an observation, a direct answer or a practical next step, and Mani still guides.
    assert ("A reply need not ask: it may end on an acknowledgement, an observation, a direct answer or a practical "
            "next step when that serves them better, and then its last sentence still gives them somewhere to go, "
            "never an invitation to say more.") in core
    assert "always ends with one" not in seeded().require("style_directive").content
    # A Reflective chat of 2026-12-14 answered "maybe I'm not good enough" and "not worth investing in" with the
    # other side of each, and went back to a doubt she had just set aside.
    assert "Never the other side of that conclusion, and never a step they did not ask for." in understand
    assert "never return to a doubt they just set aside" in understand
    # Something heavy is answered in every phase, so the rule sits where every phase reads it.
    assert "Never leave it empty then, in every phase and inside the framework" in core
    assert "never worked through as a list" in understand and "How is this affecting you personally?" not in understand
    assert "never in the reply to something heavy they have just told you" in understand
    for name in CHECKLIST:
        assert name not in phases.lower() and name not in core.lower(), name
    assert all("never" in sentence.lower() for sentence in sentences(understand) if "cost" in sentence.lower())
    assert 'Never ask "what does it cost you"' in understand
    assert CONDITIONAL_CHOICE in understand
    assert "then stay with it, as with numbness, rather than look for one." in understand
    assert "A first message that names only a feeling is asked what has been happening." in understand
    assert "sleep and eat" not in understand


TURNS_BACK = "the one question that turns back to what is still unresolved"


def test_after_frustration_a_feelings_answer_or_a_step_back_the_reply_asks_the_question_that_turns_back():
    """The arc design, 5.5: her reply after "this isn't helping" asks the question that opens what is unresolved."""
    phases, core = seeded().require("phases").content, seeded().require("mani").content
    for told in (composer.section(phases, "feelings"), STEPPED_BACK):
        assert TURNS_BACK in told, told[:60]
    # Frustrated with Mani, they are asked from a new angle, never the question that frustrated them (muhammad,
    # 2026-12-08).
    assert "what is still unresolved from a new angle, never the one that frustrated them" in core
    assert "Leave it out when they are frustrated" not in core


def test_practical_and_effectiveness_say_the_plan_once():
    """The live test recapped a settled plan three and four times (topics T2 and T3), in effectiveness too."""
    phases = seeded().require("phases").content
    assert "Never recap the plan after that." in composer.section(phases, "practical")
    assert ("- Never recap the plan they agreed: the conclusion reinforces it once."
            in composer.section(phases, "effectiveness"))


def test_a_held_turn_reads_the_safety_sections_and_a_tap_that_starts_reads_the_frameworks():
    assert prompt_phase({}, None, offered("abcde"), held=True, starting=True) == SAFETY
    assert prompt_phase({}, None, offered("abcde"), held=False, starting=True) == phase.FRAMEWORK
    assert prompt_phase({}, None, offered("abcde"), held=False, starting=False) == phase.OFFER
    assert prompt_phase({"phase": "practical"}, None, None, held=False, starting=False) == phase.PRACTICAL


def test_the_open_offer_line_says_which_step_is_showing_and_a_typed_answer_decides():
    """Review Focus 1: typed under her buttons or her explanation, a clear yes starts the set at its first stage and a
    clear no declines it."""
    lead_in = facts_for(ctx(), open_offer=offered("abcde"))
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "Your last reply offered ABCDE" in lead_in and "explanation of ABCDE is showing" in steps
    for told in (lead_in, steps):
        assert "A clear yes in their words starts it" in told and "action to stop" in told
        assert "Rather keep talking: set keeps_chatting" in told
        assert "what they already told you for that stage" in told and "one moment" not in told
        assert "her buttons show again under your reply" in told and "set aside" not in told


def test_the_offer_line_says_a_second_reply_that_is_not_an_answer_sets_it_aside():
    """Spec 5.3: the offer is kept open once; the facts say what the next untapped reply does."""
    kept = facts_for(ctx(), open_offer=offered("abcde"), record={"offer_kept": True})
    assert "the offer is set aside" in kept and "her buttons show again" not in kept


def test_the_yes_that_starts_a_set_never_skips_its_first_stage():
    """muhammad's tester: a first "yes" that already describes the activating event skipped straight past A to a
    later stage. The fact names the first stage and its line, so the model opens there even when their message
    already told it."""
    steps = facts_for(ctx(), open_offer=offered("abcde", "steps"))
    assert "set stage to its first stage, `activate`" in steps and "A is for Activating Event." in steps
    assert "even when their message already tells the event or a later step" in steps
    assert "Never open with a later stage's line" in steps


def test_the_last_stage_asks_how_they_feel_and_the_check_in_presumes_no_success():
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "ask how they are feeling after working through this" in last and "set action to finish" in last
    assert "open to exploring practical options" in last and "ready_for_steps" in last, "her Workplace E"
    assert "say a feeling is still there, ask whether they would like practical ways to manage" in last, "Lolly, 12-11"


def test_help_already_given_is_carried_into_the_options_after_the_last_stage():
    """Manasa, 2026-12-14: in her Directive chat Mani gave her wording before the framework and after E offered to
    work out what to say as if none had been given. In every style, wording, a step or a plan already given is named
    and adapted, a worry about it still open is taken up in that reply, and the options start from it."""
    last = facts_for(ctx(), running=running("abcde", "effective"))
    assert "when you already gave them wording, a step or a plan for it in this conversation, name it in a few words" in last
    assert "ask whether they would like to adapt it or use it as it is" in last
    assert "a worry about using it that is still open is taken up in the same reply" in last
    assert "one they resolved is never raised again" in last
    practical = composer.section(seeded().require(cache.PHASES_PROMPT).content, "practical")
    assert ("When you already gave them wording, a step or a plan, start from it: adapt it with them or go on from "
            "it, and set out other approaches only when they want something different.") in practical
    assert "believing it or not" in last and "in their own words" not in last, "her E: they respond to the alternative"
    check_in = facts_for(ctx(), running=running("abcde", "feelings_check"))
    assert "never calling the set a success" in check_in and "force no question" in check_in
    assert "what is still open" in check_in and "No praise" in check_in, "R172: the close names what is still open"
    assert "if it didn't help" in check_in and "only if one would clearly help" in check_in and "is for" not in check_in
    assert "practical options come next" not in check_in, "not_helped steps back instead"


def test_a_held_feelings_check_is_about_their_safety_and_promises_no_close():
    """The final review, 2026-11-18: held for safety, the check's line still said to ask nothing and that code closes."""
    held = facts_for(ctx(safety="unsure"), running=running("abcde", "feelings_check"), holding=True)
    assert "ask nothing" not in held and "code closes the set" not in held and "safety" in held
    assert "say nothing about the set or a next step" in held


def test_no_offer_is_allowed_in_the_reply_to_their_first_message():
    assert "You cannot offer" in facts_for(ctx(), person_messages=1)
    assert "You cannot offer" not in facts_for(ctx(), person_messages=2)


ALL_SETS = ["abcde"]


def offerable_for(**given) -> tuple[str, ...]:
    base = dict(record={}, running=None, open_offer=None, holding=False, person_messages=5, state=State.CLEAR)
    return offerable(CONFIG, **{**base, **given})


def test_the_sets_a_reply_may_offer_are_the_active_ones_with_a_declined_one_kept_for_when_they_ask():
    active = ("abcde", "thought_reframe")
    assert offerable_for() == active
    assert offerable_for(record={"declined": ["abcde"]}) == active
    assert offerable_for(record={"finished": ["abcde"], "unhelped": ["abcde"]}) == active


def test_nothing_may_be_offered_when_code_would_refuse_it_and_the_facts_say_so():
    for refused in (dict(person_messages=1), dict(record={"finished": ["abcde"]}), dict(holding=True),
                    dict(state=State.UNSURE), dict(open_offer=offered("abcde")),
                    dict(record={"safety_unresolved": True}, person_messages=9),
                    dict(record={"offer_barred": True})):
        assert offerable_for(**refused) == (), refused
    assert "You cannot offer" in facts_for(ctx(), record={"finished": ALL_SETS})


NOT_YET = "No offer can be made yet."
WHEN_IT_FITS = "Introduce the framework, before any practical steps, once you understand their situation and what they want"


def test_the_understand_lines_name_the_phase_then_an_offer_only_when_it_fits():
    """Lolly, 2026-10-12 (R1) and 2026-12-02 (R220), and Manasa, 2026-12-14: no offer comes in the reply to their first
    message; from their second the framework comes when it fits and would help, never because a message count says
    so, and when it would not help the reply says framework_unfit."""
    first, second, twelfth = (facts_for(ctx(), person_messages=n) for n in (1, 2, 12))
    for told in (first, second, twelfth):
        assert "The conversation is in its understand phase." in told
        assert "Introduce the framework in this reply" not in told
    assert NOT_YET in first and WHEN_IT_FITS not in first
    assert WHEN_IT_FITS in second and "set framework_unfit" in second and NOT_YET not in second
    assert WHEN_IT_FITS in twelfth
    assert "The conversation is in its framework phase" in facts_for(ctx(), running=running("abcde", "belief"))


def test_the_offer_lines_stop_once_it_was_made_barred_or_refused_and_never_reach_a_held_turn():
    for given in (dict(record={"offer_made": True, "set_aside": True}), dict(record={"offer_barred": True}),
                  dict(record={"safety_unresolved": True}), dict(holding=True), dict(state=State.UNSURE)):
        told = facts_for(ctx(), person_messages=8, **given)
        assert WHEN_IT_FITS not in told and NOT_YET not in told, given
    held = facts_for(ctx(safety="unsure"), person_messages=4, holding=True)
    assert NOT_YET not in held and "The conversation is in its understand phase." in held


def test_no_facts_line_lists_what_is_still_to_learn():
    """Spec 5.2: the checklist is gone, with no per-turn list of things still to learn."""
    for record in ({}, {"phase": "understand", "stepped_back": True, "finished": ["abcde"], "offer_made": True},
                   {"set_aside": True, "offer_made": True}):
        for count in (1, 5, 8):
            assert "Still to learn" not in facts_for(ctx(), record=record, person_messages=count), (record, count)


def test_after_an_offer_was_set_aside_the_facts_say_another_comes_only_if_they_ask():
    """Code refuses an offer after one was set aside unless they ask, so the facts say so before the reply."""
    assert ON_ASK in facts_for(ctx(), record={"set_aside": True, "phase": "understand"})
    assert ON_ASK not in facts_for(ctx())


def test_after_keep_chatting_the_belief_the_offer_named_is_taken_up_in_conversation_when_it_returns():
    """Run 6 (2026-12-09): after Keep chatting, "people always are when its me asking" came back while they weighed
    an option and was left alone. Someone who declines the framework turned down a procedure, not the help (muhammad):
    the belief is taken up as it is after an ask for help stopped the framework, also as a reason for doubting a step."""
    for went_on in ({"offer_made": True, "set_aside": True, "phase": "practical"},
                    {"offer_made": True, "declined": ["abcde"], "set_aside": True, "phase": "understand"}):
        told = facts_for(ctx(), record=went_on)
        assert BELIEF_AFTER_KEEP_CHATTING in told and ON_ASK in told, went_on
    doubting = "When it comes back as their reason for doubting a step, take it up before you go on with the step."
    assert doubting in BELIEF_AFTER_KEEP_CHATTING and doubting in BELIEF_RETURNS
    # Help asked for before any offer sets the framework aside with no belief named; a framework that ran since, an
    # offer still open, and a turn held for safety say nothing of it.
    aside = {"offer_made": True, "set_aside": True, "phase": "practical"}
    assert BELIEF_AFTER_KEEP_CHATTING not in facts_for(ctx(), record={"set_aside": True, "phase": "practical"})
    assert BELIEF_AFTER_KEEP_CHATTING not in facts_for(ctx(), record={**aside, "finished": ["abcde"]})
    assert BELIEF_AFTER_KEEP_CHATTING not in facts_for(ctx(), record=aside, open_offer=offered("abcde"))
    assert BELIEF_AFTER_KEEP_CHATTING not in facts_for(ctx(safety="unsure"), record=aside, holding=True)


def test_an_offer_they_ask_for_says_yes_and_asks_nothing():
    """Run 6 (2026-12-09): "can we try that abcde thing after all" in the practical phase got a question with the
    offer's buttons under it, because the rule that an offer asks nothing is in the understand phase's text only."""
    assert "ask nothing, because her buttons follow" in ON_ASK


def test_after_a_no_or_a_set_that_was_not_helping_the_facts_say_it_comes_back_only_if_they_ask():
    """Spec 5.2 and 9 ("unless they ask"): the final review found the facts said never to offer it again."""
    for record in ({"declined": ["abcde"], "set_aside": True, "phase": "understand"},
                   {"finished": ["abcde"], "unhelped": ["abcde"], "stepped_back": True, "phase": "practical"}):
        told = facts_for(ctx(), record=record)
        assert ON_ASK in told and "Never offer" not in told and "You cannot offer" not in told, record
    completed = facts_for(ctx(), record={"finished": ["abcde"], "phase": "practical"})
    assert "Never offer a set again" in completed and "You cannot offer" in completed and ON_ASK not in completed


def test_after_understand_the_facts_say_where_the_phase_stands_and_leave_what_to_do_to_its_section():
    """Each rule has one home (muhammad, 2026-12-03): the phase's section says what Mani does, and the facts only what
    the conversation does not show, so the same instruction never reaches the model twice in different words."""
    practical = facts_for(ctx(), record={"phase": "practical", "finished": ["abcde"]})
    assert "action gather" in practical and "most helpful" in practical and "one at a time" not in practical
    takeaway = facts_for(ctx(), record={"phase": "takeaway", "finished": ["abcde"]})
    assert "The conversation is in its takeaway phase." in takeaway and "how they feel now" not in takeaway
    effectiveness = facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"]})
    assert "the conclusion only when you set ready_to_conclude" in effectiveness
    assert "Library resource by name" not in effectiveness
    held = facts_for(ctx(safety="unsure"), record={"phase": "practical", "finished": ["abcde"]}, holding=True)
    assert "The conversation is in its practical phase." in held and "gather" not in held


def test_after_the_conclusion_the_facts_never_ask_for_another():
    told = facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"], "concluded": True})
    assert "ready_to_conclude" not in told and "You gave the conclusion already" in told
    assert "You gave the conclusion already" in facts_for(ctx(), record={"phase": "after", "concluded": True})


def test_after_a_wish_to_stop_showed_the_close_the_conclusion_is_still_asked_for():
    """The controller's ruling on the final review's M8: a stop shows the closing buttons, never the conclusion."""
    told = facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"], "close_shown": True})
    assert "set ready_to_conclude" in told and "You gave the conclusion already" not in told
    assert "closing buttons follow" not in told
    assert "closing buttons follow" in facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"]})


def test_the_effectiveness_line_never_claims_every_message_there_answers_how_they_feel():
    """The final review's M4: "this message answers it" was false on every turn after the first."""
    told = facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"]})
    assert "this message answers it" not in told


def test_after_the_step_back_the_facts_go_back_to_what_is_unresolved():
    back = {"phase": "understand", "stepped_back": True, "finished": ["abcde"], "offer_made": True}
    first = facts_for(ctx(), record=back)
    assert "stay with their answer" in first and "No step" in first and "set ready_for_steps" not in first
    told = facts_for(ctx(), record={**back, "unresolved_heard": True})
    assert "not helped by what you worked on" in told and "set ready_for_steps" in told
    held = facts_for(ctx(safety="unsure"), record=back, holding=True)
    assert "not helped by what you worked on" not in held


def test_the_reply_that_concludes_is_told_the_titles_in_the_conversations_section_and_none_once_it_is_given():
    config = dataclasses.replace(CONFIG, resources={"Strengthening Your Confidence": "BuildingHabits",
                                                    "Winding Down for Sleep": "Sleep"})
    concluding = {"phase": "effectiveness", "library": "Sleep"}
    text = facts(ctx(), config, **{**FACT_ARGS, "record": concluding})
    assert "Winding Down for Sleep" in text and "Strengthening Your Confidence" not in text
    elsewhere = facts(ctx(), config, **{**FACT_ARGS, "record": {"phase": "effectiveness"}})
    assert "Winding Down for Sleep" in elsewhere and "Strengthening Your Confidence" in elsewhere
    assert "Winding Down for Sleep" not in facts(ctx(), config, **{**FACT_ARGS, "record": {"phase": "after",
                                                                                           "concluded": True}})
    held = facts(ctx(), config, **{**FACT_ARGS, "record": concluding, "holding": True})
    assert "Winding Down for Sleep" not in held


def test_the_conclusion_follows_only_when_it_helped_or_they_are_settled_and_otherwise_asks_what_is_unresolved():
    told = facts_for(ctx(), record={"phase": "effectiveness", "finished": ["abcde"]})
    assert "This reply is the conclusion only when you set ready_to_conclude." in told
    concluded = facts_for(ctx(), record={"phase": "effectiveness", "concluded": True})
    assert "You gave the conclusion already" in concluded and "ready_to_conclude" not in concluded


def test_a_plan_agreed_before_a_goodbye_is_asked_about_when_they_return():
    """PR 65 review 1: their next reply enters effectiveness, so it is told the job."""
    for record in ({"phase": "practical", "plan_agreed": True},
                   {"phase": "understand", "offer_made": True, "plan_agreed": True}):
        told = facts_for(ctx(), record=record)
        assert PLAN_WAITING in told and "code asks what feels most helpful" in told, record
        assert PLAN_WAITING not in facts_for(ctx(safety="unsure"), record=record, holding=True), record
    assert PLAN_WAITING not in facts_for(ctx(), record={"phase": "practical", "plan_agreed": False})


def test_after_didnt_help_at_the_feelings_check_the_facts_say_only_the_step_back():
    """PR 65 review 3: the facts said both that the set was worked through and that it did not help."""
    record = {"phase": "understand", "stepped_back": True, "finished": ["abcde"], "unhelped": ["abcde"],
              "offer_made": True}
    for heard, line in ((False, STAY_WITH_ANSWER), (True, STEPPED_BACK)):
        told = facts_for(ctx(), record={**record, "unresolved_heard": heard})
        assert line in told and "They finished in this conversation" not in told and "Never offer" not in told


def test_after_feel_the_same_a_plan_is_agreed_only_for_steps_added_or_changed_since_the_check():
    """The review of Task 3: back in practical, the plan already agreed must not reopen the check by itself."""
    line = "set action gather only for steps added or changed since you asked how they feel"
    assert line in facts_for(ctx(), record={"phase": "practical", "finished": ["abcde"], "unsettled": True})
    assert line not in facts_for(ctx(), record={"phase": "practical", "finished": ["abcde"]})
    assert line not in facts_for(ctx(), record={"phase": "practical", "unsettled": False})


def test_a_conversation_in_the_safety_track_may_offer_nothing_and_is_told_why():
    """muhammad, 2026-12-01: no ABCDE offer for the rest of a conversation in which thoughts of ending their life were
    disclosed; the facts carry one line for the track."""
    track = {"safety_track": True}
    assert offerable_for(record=track, person_messages=12) == ()
    told = facts_for(ctx(), record=track, person_messages=12)
    assert SAFETY_TRACK_LINE in told and SAFETY_TRACK_LINE not in facts_for(ctx(), person_messages=12)


def test_the_safety_track_gets_one_coherent_set_of_safety_lines_and_no_framework_line():
    """The controller's ruling, 2026-12-01: inside the track the facts never ask for a safety question each reply, and
    a framework running or offered when the track began is not mentioned."""
    track = {"safety_track": True, "worry_plan_asked": True}
    told = facts_for(ctx("unsure"), record=track, person_messages=12, holding=True,
                     running=running("abcde", "belief"), open_offer=offered("abcde", "offering"))
    assert SAFETY_TRACK_LINE in told
    assert "Judge their message for it first" not in told
    assert "ABCDE" not in told
    for said in ("plan question", "988", "one", "style"):
        assert said in SAFETY_TRACK_LINE, said


def test_the_safety_track_line_says_an_explanation_of_misread_words_ends_it():
    """The client's test of 2026-12-04: "i am done" about a business partner was read as thoughts. Code leaves the
    track when the model marks their explanation clarified, so the line never tells it the track cannot end."""
    assert "to its end" not in SAFETY_TRACK_LINE
    assert "clarified" in SAFETY_TRACK_LINE and "never meant" in SAFETY_TRACK_LINE


def test_a_running_stage_is_stayed_on_until_it_is_clear_and_the_next_line_waits_for_the_move():
    """muhammad, 2026-12-03: the framework is not a questionnaire. In the Supportive work chat a reply said "E is for
    Effective New Belief" and then asked what they had meant at D."""
    told = facts_for(ctx(), running=running("abcde", "dispute"))
    assert "Stay on it while anything about it is still unclear." in told
    assert "say it only in the reply that moves there, once this stage's purpose is met" in told
    section = composer.section(seeded().require(cache.PHASES_PROMPT).content, "framework")
    assert "never a questionnaire" in section and "A reply that stays says no stage line." in section


def test_a_bare_choice_between_options_is_not_a_reason_to_gather_the_plan():
    """The fear-of-being-fired chat (2026-12-03, Supportive): they picked the résumé and the finances from three options
    and the next reply gathered the plan, with nothing worked through and the fear at work never named."""
    practical = composer.section(seeded().require(cache.PHASES_PROMPT).content, "practical")
    assert "after at least one option or step has been worked through with them, their message says what they will do" in practical


def test_a_goodbye_after_working_something_through_names_what_they_take_with_them():
    """The same chat: "Feel the same", then "i think it's ok", got "Okay, we can leave it there. Take care." """
    core = seeded().require("mani").content
    assert "When they leave after working something through" in core and "what they take with them" in core
    assert "A no to the question you just asked answers that question" in core


def test_inside_the_framework_no_practical_step_or_recommendation_is_given_and_e_offers_only_the_belief():
    """The job-in-another-city chat (2026-12-03, Directive): the E reply held "I'd lean toward taking the job", a list
    of things to check, and the belief last; C carried "I recommend…" as well."""
    section = composer.section(seeded().require(cache.PHASES_PROMPT).content, "framework")
    assert "wait for the practical phase" in section and "never say which choice you would make" in section
    # Her D asks about something untried ("Have you tried telling him what you can realistically deliver…?").
    assert "At D, something they have not tried may be put to them as a question, never as a step to take." in section


def test_a_goodbye_after_work_is_told_which_exercises_it_may_recommend():
    """muhammad, 2026-12-14: the cadence always ends with a Library exercise, also when they leave before the
    conclusion. Once the options began or a framework ended, every reply is told the titles and that a goodbye
    recommends one; never before any work, after the conclusion, or while a safety worry is open. Manasa,
    2026-12-15: a goodbye before any work recommends none and ends naturally."""
    leaving = "If they want to stop here, your goodbye offers one Library exercise as support they may want"
    # Manasa, 2026-12-15, rewrote "I recommend…" in a goodbye as "If you'd like a little support beforehand, … in
    # the Library could be helpful."
    assert ("then offers the one Library exercise that fits as support they may want for what is ahead of them, in "
            "conversational words and by its exact title from the facts") in seeded().require("mani").content
    # She found "…may help you build confidence in your work" repetitive: the exercise is tied to their situation.
    assert ("one Library resource by name, in a paragraph of its own, offered as support they may want for what is "
            "ahead of them (the meeting tomorrow, the next time it happens), with what it could help them do there, "
            "never its title said again;") in (
        seeded().require(cache.PHASES_PROMPT).content)
    titles = "The Library exercises you may recommend, by exact title:"
    config = dataclasses.replace(CONFIG, resources={"Winding Down for Sleep": "Sleep"})

    def told_for(context, record):
        return facts(context, config, **{**FACT_ARGS, "state": State(context.thread.safety), "record": record})

    for record in ({"phase": "practical"}, {"phase": "takeaway"}, {"phase": "effectiveness"},
                   {"phase": "understand", "finished": ["abcde"]}):
        told = told_for(ctx(), record)
        assert leaving in told and told.count(titles) == 1, record
    # Manasa's Reflective chat of 2026-12-14: she left at the feelings check and the goodbye named no exercise.
    feeling = facts(ctx(), config, **{**FACT_ARGS, "running": running("abcde", "feelings_check")})
    assert leaving in feeling and feeling.count(titles) == 1
    for told in (told_for(ctx(), {"phase": "understand"}),
                 facts(ctx(), config, **{**FACT_ARGS, "running": running("abcde", "effective")}),
                 told_for(ctx(), {"phase": "after", "concluded": True}),
                 told_for(ctx(safety="unsure"), {"phase": "practical"}), told_for(ctx(safety="unsure"), {})):
        assert leaving not in told and titles not in told


def test_the_framework_waits_until_mani_understands_what_happened():
    """A Directive chat of 2026-12-15: the offer came at her 4th message because "their fear and doubts are clear
    enough", and what her manager had said about the decision only came out at stage A."""
    understand = composer.section(seeded().require(cache.PHASES_PROMPT).content, "understand")
    assert ("Before you introduce the framework, consider what they have tried, how they are responding and what "
            "they want, and recognize what they already told you. Introduce it once you understand what happened "
            "and can name the belief accurately") in understand
    # Manasa, 2026-12-15: the areas are principles that guide Mani's judgment, never another mandatory exchange.
    assert "asked for before the framework" not in understand
    # Manasa, 2026-12-15: a reply adds a meaningful observation and never largely repeats what they provided.
    assert ("An observation sets two things they told you beside each other, or names what follows from them, so "
            "they see something they may have overlooked; it is never one thing they said, said again.") in (
        seeded().require("mani").content)
