# ABOUTME: Whole turns against a live database with a scripted model: what the one-call turn sends, stores and shows.
# ABOUTME: The model is faked; every write, policy, framework move and safety pause under test is real.

import datetime as dt
import json
import uuid

import pytest

from mani.auth.jwt import Claims
from mani.chat import crisis, runner
from mani.chat.greeting import WHAT_HELPED
from mani.config import get_settings
from mani.chat.reply import Event, Person, Question, Safety, Said, Signals
from mani.chat.safety import Urgency
from mani.db import pool, threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.models.rows import TechniqueOutcome, TechniqueState
from tests.integration.fixtures import ALICE, last_user_message_id, put_record, said, send, start, thread_row

# A worry that is not yet a danger: the turn is held and nothing pauses.
WORRIED = Safety(level="unsure", why="might not be safe")
# The act going on with help refused: the safety pause (section 9.3).
PLANNED = Safety(level="danger", own_life="plan", why="a plan")
LEAD_IN = said("Lead-in.", action="offer", framework="abcde")
ASKS = Signals(asks_for_framework=True)


def facts_of(scripted) -> str:
    return scripted.last_messages[-1]["content"]


async def technique_of(alice, thread_id):
    from mani.db import pool

    async with pool.as_user(alice) as conn:
        return (await threads.load_turn_context(conn, thread_id, ALICE)).technique


async def put_technique(thread_id, framework_id: str, outcome: TechniqueOutcome, phase: str | None) -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await threads.apply(conn, thread_id, ALICE, threads.ThreadUpdates(technique=TechniqueState(
            thread_id=thread_id, framework_id=framework_id, outcome=outcome, phase=phase, at_message_count=4)))


async def all_hosts_down(*_, **__):
    raise ServiceError("all hosts failed", ErrorCategory.LLM_UNAVAILABLE, retryable=True)


async def test_a_turn_costs_exactly_one_provider_call_and_sends_the_text_as_written(alice, model):
    scripted = model(said("That sounds heavy. What happened?", notes="first"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "I had a hard day")
    assert scripted.calls == 1
    assert turn.content == "That sounds heavy. What happened?" and turn.prompts == []


async def test_dashes_are_replaced_and_nothing_else_in_the_text_changes(alice, model):
    model(said("It hurts — a lot."))
    thread = await start(alice)
    assert (await send(alice, thread.id, "hi")).content == "It hurts, a lot."


async def test_notes_written_by_one_turn_reach_the_next_turns_facts(alice, model):
    scripted = model(said("Go on.", notes="boss piles work; feels like a pushover"), said("I hear you."))
    thread = await start(alice)
    await send(alice, thread.id, "my boss keeps piling work on me")
    await send(alice, thread.id, "yeah")
    assert "Your notes from your last turn: boss piles work; feels like a pushover" in facts_of(scripted)


async def test_people_and_events_carry_to_the_next_turn_and_a_new_conversation_starts_without_them(alice, model):
    """Each conversation stands alone: what one learned of their people and events never reaches another."""
    scripted = model(
        said("That's soon.", people=[Person(called="my sister", relation="sister", told="won't be there")],
             events=[Event(what="Thanksgiving alone this Thursday", when="upcoming")]),
        said("I hear you."),
    )
    thread = await start(alice)
    await send(alice, thread.id, "thanksgiving is thursday and my sister won't be there")
    await send(alice, thread.id, "yeah")
    assert ("my sister (sister): won't be there" in facts_of(scripted)
            and "[upcoming] Thanksgiving alone this Thursday" in facts_of(scripted))
    other = await start(alice)
    await send(alice, other.id, "hi")
    assert "my sister" not in facts_of(scripted) and "Thanksgiving" not in facts_of(scripted)


async def test_an_open_chat_reply_keeps_one_question_and_the_next_turn_hears_what_it_was_for(alice, model):
    scripted = model(
        said("You keep saying yes. Why is that?\n\nWhat do you tell yourself would happen if you said no?",
             question=Question(latest="answer", intent="Belief")),
        said("Fair. I've been asking a lot. What would help?", question=Question(latest="frustrated", intent="wants")),
        said("I hear you."),
    )
    thread = await start(alice)
    first = await send(alice, thread.id, "i always say yes to my sister")
    assert first.content == "You keep saying yes.\n\nWhat do you tell yourself would happen if you said no?"
    # After frustration the reply keeps the one question that turns back to what is unresolved (the arc design, 5.5).
    assert ((await send(alice, thread.id, "stop asking me things")).content
            == "Fair. I've been asking a lot. What would help?")
    await send(alice, thread.id, "ok")
    assert ('[belief] "What do you tell yourself would happen if you said no?"; [wants] "What would help?".'
            in facts_of(scripted))


async def test_a_question_their_next_message_answers_is_told_as_already_answered(alice, model):
    scripted = model(
        said("That stings.\n\nWhat did he say?", question=Question(intent="situation")),
        said("Lazy is a hard word to hear.", question=Question(latest="answer", answered="called me lazy")),
        said("I hear you."),
    )
    thread = await start(alice)
    await send(alice, thread.id, "my boss had a go at me")
    await send(alice, thread.id, "he called me lazy in front of everyone")
    await send(alice, thread.id, "yeah")
    assert '[situation] "What did he say?" (already answered: "called me lazy")' in facts_of(scripted)


async def test_a_reply_reaches_them_with_its_own_question_last_and_every_sentence_whole(alice, model):
    """At most one question per reply in every style: the one the reply chose, in any form, after its text. A question
    the text slipped in is taken out whole; a guarded turn keeps its last question and every statement (the arc design,
    5.4: a safety turn asks one question)."""
    scripted = model(
        said("Your sister leans on you a lot. Why do you think that is?",
             question=Question(latest="answer", intent="situation", ask="Tell me about the last time she asked.")),
        said("Okay.", question=Question(latest="answer", intent="wants", ask="What would you want her to hear?")),
        said("B is for Belief. What went through your mind?", stage="belief",
             question=Question(ask="What did you tell yourself about it?")),
        said("That sounds frightening. Are you hurt?", level="unsure", safety=Safety(level="unsure"),
             question=Question(ask="Is anyone with you right now?")),
    )
    thread = await start(alice, style="Directive")
    first = await send(alice, thread.id, "my sister always asks me for money")
    assert first.content == "Your sister leans on you a lot.\n\nTell me about the last time she asked."
    assert first.trace["question_cut"] == "question in the text"
    await send(alice, thread.id, "last week, again")
    assert '[situation] "Tell me about the last time she asked."' in facts_of(scripted)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "activate")
    stage = await send(alice, thread.id, "she called friday and i said yes")
    assert stage.content == "B is for Belief.\n\nWhat did you tell yourself about it?"
    guarded = await send(alice, thread.id, "i don't want to be here anymore")
    assert guarded.content == "That sounds frightening.\n\nIs anyone with you right now?"


async def test_a_held_worry_whose_text_already_asks_its_question_asks_it_once(alice, model):
    """TC-13 (2026-11-25): with a worry held, the text and the chosen question both carried the same question, and the
    person read it twice."""
    question = "How long has it been like this for you?"
    model(said("Okay. That's clear.", level="unsure", safety=Safety(level="unsure")),
          said(f"So it's exhaustion more than anything.\n\n{question}", question=Question(latest="answer", ask=question)))
    thread = await start(alice)
    await send(alice, thread.id, "i feel numb lately. i wish i could disappear")
    turn = await send(alice, thread.id, "no, i'd never hurt myself. i'm just exhausted")
    assert turn.content == f"So it's exhaustion more than anything.\n\n{question}"
    assert turn.trace["enforced"] == ["repeated_question"]


async def test_a_forbidden_word_and_a_banned_line_never_reach_them_and_the_trace_counts_both(alice, model):
    """Behavioral Framework and Safety Guardrails section 6, which the prompt alone let through (TC-03, TC-17)."""
    model(said("I'm here for you. Two words, and they land hard.",
               question=Question(latest="adds_more", ask="What happened when you were struggling last time?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "she just said 'whatever' and left")
    assert turn.content == "Two words, and they hit hard.\n\nWhat happened when you were finding it hard last time?"
    assert turn.trace["enforced"] == ["forbidden_word:land", "forbidden_word:struggling", "banned_line_removed"]


async def test_a_directive_reply_as_long_as_hers_reaches_them_whole(alice, model):
    """Her Directive replies run four or five sentences (S-D 76-81), so no sentence count is held (retired, E3)."""
    model(said("A job you believe in can still cost too much. You've said it twice. That matters a lot.",
               question=Question(latest="answer", ask="What feels hardest about it?")))
    thread = await start(alice, style="Directive")
    turn = await send(alice, thread.id, "i love the work but it's eating my evenings")
    assert turn.content == ("A job you believe in can still cost too much. You've said it twice. That matters a lot."
                            "\n\nWhat feels hardest about it?")
    assert "enforced" not in turn.trace


async def test_an_opening_this_conversation_already_used_is_dropped_when_the_rest_stands(alice, model):
    """Pacing Rules and R116: the openers ledger was shown to the model, but nothing enforced it (CQ-5)."""
    model(said("That makes sense. The work kept coming.", question=Question(latest="answer", ask="What came first?")),
          said("That makes sense. The evenings went too.", question=Question(latest="answer", ask="When did that start?")))
    thread = await start(alice)
    await send(alice, thread.id, "work has been a lot")
    turn = await send(alice, thread.id, "and now my evenings are gone")
    assert turn.content == "The evenings went too.\n\nWhen did that start?"
    assert turn.trace["enforced"] == ["opener_dropped"]


async def test_a_chosen_question_that_asks_two_reaches_them_as_one(alice, model):
    """At most one question per reply (Pacing Rules): the chosen question itself may ask two."""
    model(said("That week sounds long.", question=Question(
        latest="answer", ask="What happened on Friday? Was it the same as last time?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "friday was the worst of it")
    assert turn.content == "That week sounds long.\n\nWhat happened on Friday?"
    assert turn.trace["enforced"] == ["second_question_removed"]


# Four ordinary exchanges first: an offer may come with the person's 5th message at the earliest.
WARM_UP = (said("Go on."), said("Tell me more."), said("I hear you."), said("That sounds like a lot."))


async def warm_up(alice, thread_id) -> None:
    for message in ("work has been a lot lately", "my boss keeps adding things", "i stay late every night",
                    "i'm worn out by friday"):
        await send(alice, thread_id, message)


async def abcde_explanation(style: str = "supportive", purpose: str | None = None) -> str:
    from mani.chat import greeting
    from mani.prompts import cache

    return greeting.explanation((await cache.load()).registry.get("abcde"), style, purpose)


START = ["Start ABCDE", "Keep chatting"]
OFFER = ["Try it", "Tell me more", "Keep chatting"]


async def test_a_clear_offer_is_the_lead_in_with_her_three_buttons(alice, model):
    model(*WARM_UP, said("Just because a belief feels true doesn't mean it is. How could you test that thought?",
               action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i always feel like a pushover")
    assert [p.label for p in turn.prompts] == OFFER
    assert (await technique_of(alice, thread.id)).outcome is TechniqueOutcome.OFFERED


async def test_the_reply_that_makes_the_offer_asks_nothing(alice, model):
    """Her three buttons are the answer to the invitation. One offer in 99 over eight days (2026-12-09) ended "How do
    you feel when you think about her saying she's busy?" above Try it, Tell me more and Keep chatting."""
    model(*WARM_UP, said("A framework called ABCDE could help you look at that belief.", action="offer",
                         framework="abcde", question=Question(ask="How do you feel when she says she's busy?")))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i think people don't want me around")
    assert [p.label for p in turn.prompts] == OFFER
    assert turn.content == "A framework called ABCDE could help you look at that belief."


async def test_the_offer_runs_lead_in_explanation_then_start(alice, model):
    """Tell me more sends her explanation, with no model call, and its goal line is what the offer said ABCDE would
    help them with."""
    purpose = Signals(offer_purpose="say no without the guilt.")
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", signals=purpose),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     said("B is for Belief. What did you tell yourself?", stage="belief"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    steps = await send(alice, thread.id, "Tell me more")
    assert scripted.calls == 5 and steps.content == await abcde_explanation(purpose="say no without the guilt")
    assert "The goal is to help you say no without the guilt." in steps.content
    assert [p.label for p in steps.prompts] == START
    await send(alice, thread.id, "Start ABCDE")
    assert (await technique_of(alice, thread.id)).phase == "activate"
    await send(alice, thread.id, "he dumped a report on me friday")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "belief"


async def test_a_typed_yes_under_her_buttons_starts_the_set_when_the_reply_opens_a(alice, model):
    """Review Focus 1: "yes let's do it" typed instead of Try it."""
    scripted = model(*WARM_UP, LEAD_IN,
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "yes let's do it")
    assert "A clear yes in their words starts it" in facts_of(scripted) and turn.prompts == []
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


async def test_try_it_starts_the_first_stage_at_once(alice, model):
    scripted = model(*WARM_UP, LEAD_IN,
                     said("A is for Activating Event. Your boss keeps adding things. Is that the situation?",
                          stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "Try it")
    assert scripted.calls == 6 and turn.prompts == []
    assert "They tapped to start ABCDE" in facts_of(scripted)
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


async def test_a_typed_reply_to_the_lead_in_keeps_the_offer_open_once_and_a_second_sets_it_aside(alice, model):
    """Spec 5.3 (the live test: any typed reply made the offer lapse for good): the first is answered with her buttons
    again under it, the second sets the offer aside with none."""
    scripted = model(*WARM_UP, LEAD_IN, said("That's a fair way to start."), said("Let's keep talking about it."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    kept = await send(alice, thread.id, "maybe look at what i've actually managed?")
    assert kept.content == "That's a fair way to start." and [p.label for p in kept.prompts] == OFFER
    assert (await technique_of(alice, thread.id)).phase == "offering"
    assert (await thread_row(alice, thread.id)).understanding["offer_kept"] is True
    aside = await send(alice, thread.id, "i don't know, it's just a lot")
    assert "Your last reply offered ABCDE" in facts_of(scripted) and "the offer is set aside" in facts_of(scripted)
    assert aside.prompts == [] and (await technique_of(alice, thread.id)).phase is None
    record = (await thread_row(alice, thread.id)).understanding
    assert record["set_aside"] is True and record["phase"] == "understand" and "offer_kept" not in record


async def test_try_it_typed_with_a_full_stop_starts_the_set(alice, model):
    """Spec 5.3: her label typed whole acts as the tap, though it does not match the button letter for letter."""
    scripted = model(*WARM_UP, LEAD_IN, said("A is for Activating Event. What happened?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "try it.")
    assert "They tapped to start ABCDE" in facts_of(scripted) and turn.prompts == []
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


async def test_start_abcde_typed_after_keep_chatting_starts_the_set(alice, model):
    """The live test: "Start ABCDE" typed with no live offer did nothing."""
    scripted = model(*WARM_UP, LEAD_IN, said("Sure, let's keep talking."), said("Go on."),
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Keep chatting")
    await send(alice, thread.id, "he did it again today")
    turn = await send(alice, thread.id, "Start ABCDE")
    assert "They tapped to start ABCDE" in facts_of(scripted) and turn.prompts == []
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


async def test_a_turn_after_a_safety_exchange_finds_no_open_offer_and_no_instruction_to_offer(alice, model):
    """The final review's lapsed-offer finding: one meaning of an open offer. The safety turn leaves the offer's row as
    it was; the next turn finds its buttons gone from under Mani's last reply, so the offer is set aside there, and no
    later turn is told it is open or told to offer."""
    unsure = Safety(level="unsure")
    scripted = model(*WARM_UP, LEAD_IN, said("That sounds heavy. What do you mean?", safety=unsure),
                     said("I'm glad you said."), said("Go on."), said("That's a lot."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    guarded = await send(alice, thread.id, "sometimes i wish i wasn't here")
    assert guarded.prompts == [] and (await technique_of(alice, thread.id)).phase == "offering"
    after = await send(alice, thread.id, "i just mean i'm tired")
    assert after.trace["phase"] == "understand" and (await technique_of(alice, thread.id)).phase is None
    assert (await thread_row(alice, thread.id)).understanding["set_aside"] is True
    for message in ("work is just a lot", "he added more again"):
        await send(alice, thread.id, message)
        told = facts_of(scripted)
        assert "Your last reply offered" not in told and "Introduce the framework" not in told, message


async def test_an_offer_answered_in_prose_still_reaches_practical_what_helped_effectiveness_and_one_conclusion(
    alice, model
):
    """Review Focus 1: two typed replies set the offer aside, and the conversation still reaches practical steps, what
    feels most helpful, how they feel about the plan, and one conclusion with the closing buttons once."""
    model(*WARM_UP, LEAD_IN, said("That makes sense."), said("Let's stay with it then."),
          said("Here are two options you could try.", signals=Signals(ready_for_steps=True)),
          said("Good. Start with telling him what you can deliver. How do you feel about that plan?",
               action="gather"),
          said("You have a way to say what you can deliver.", question=Question(ask="How do you feel now about saying it?", intent="feeling")),
          said("You found a way to say what you can deliver. Try the Boundaries section.",
               signals=Signals(ready_to_conclude=True)),
          said("Take care."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")

    async def phase_after(message: str):
        turn = await send(alice, thread.id, message)
        return turn, (await thread_row(alice, thread.id)).understanding.get("phase")

    kept, _ = await phase_after("i'm not sure what that means")
    assert [p.label for p in kept.prompts] == OFFER
    aside, now = await phase_after("i'd rather just talk")
    assert aside.prompts == [] and now == "understand"
    steps, now = await phase_after("i want to say no more often")
    assert steps.prompts == [] and now == "practical"
    agreed, now = await phase_after("i'll tell him what i can deliver this week")
    assert agreed.prompts == [] and now == "takeaway"
    assert agreed.content == f"Good. Start with telling him what you can deliver.\n\n{WHAT_HELPED}"
    feeling, now = await phase_after("knowing i don't have to say no outright")
    assert [p.label for p in feeling.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert now == "effectiveness"
    concluded, now = await phase_after("Feel better")
    assert [p.label for p in concluded.prompts] == CLOSE and now == "conclusion"
    later, now = await phase_after("thanks, bye")
    assert later.prompts == [] and now == "after"


async def test_keep_chatting_sets_the_offer_aside_and_it_comes_back_only_when_they_ask(alice, model):
    """Her specification: after Keep chatting, no re-offer unless they ask for the framework. The framework is skipped
    and the practical possibilities come next (muhammad, 2026-12-08)."""
    model(*WARM_UP, LEAD_IN, said("Sure, let's keep talking."),
          said("Lead-in again.", action="offer", framework="abcde"),
          said("Lead-in again.", action="offer", framework="abcde", signals=ASKS))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Tell me more")
    await send(alice, thread.id, "Keep chatting")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.OFFERED and technique.phase is None, "set aside, not declined"
    record = (await thread_row(alice, thread.id)).understanding
    assert record["set_aside"] is True and record["offer_made"] is True and record["phase"] == "practical"
    unasked = await send(alice, thread.id, "he did it again today")
    assert unasked.prompts == [] and unasked.trace["refused"] == ["offer"]
    again = await send(alice, thread.id, "ok can we try that framework now")
    assert [p.label for p in again.prompts] == OFFER


async def test_keep_chatting_in_their_own_words_sets_the_offer_aside_at_once_as_the_button_does(alice, model):
    """Lolly, 2026-12-02 (R224): "I'd rather just talk for now" under her buttons works like tapping Keep chatting."""
    model(*WARM_UP, LEAD_IN, said("Of course, let's keep talking.", signals=Signals(keeps_chatting=True)),
          said("Lead-in again.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    aside = await send(alice, thread.id, "i'd rather just talk for now")
    assert aside.prompts == [] and (await technique_of(alice, thread.id)).phase is None
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "practical"
    assert (await thread_row(alice, thread.id)).understanding["set_aside"] is True
    unasked = await send(alice, thread.id, "he did it again today")
    assert unasked.prompts == [] and unasked.trace["refused"] == ["offer"]


async def test_a_declined_framework_comes_back_only_when_they_ask_for_it(alice, model):
    """Spec 5.2 and 9: after a typed no, the framework is not offered again unless they ask for it."""
    scripted = model(*WARM_UP, LEAD_IN, said("Okay, we'll leave it.", action="stop"),
                     said("Offer again.", action="offer", framework="abcde"),
                     said("Here it is again.", action="offer", framework="abcde", signals=ASKS))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "no, i don't want to do any exercise")
    turn = await send(alice, thread.id, "still feel like a pushover")
    assert offers_in(scripted.schemas[-1]) == ["abcde", "thought_reframe"] and "only if they ask for it" in facts_of(scripted)
    assert turn.prompts == [] and turn.trace["refused"] == ["offer"]
    again = await send(alice, thread.id, "actually, can we try that ABCDE thing after all?")
    assert [p.label for p in again.prompts] == ["Try it", "Tell me more", "Keep chatting"]


async def test_a_question_asked_in_a_set_and_what_the_reply_gave_reach_the_next_turn(alice, model):
    """Repetition inside a set: the stage's question, the reply's move and its opening words are kept like any other."""
    scripted = model(
        said("That's a clear moment. B is for Belief. What went through your mind?", stage="belief",
             said=Said(move="acknowledge", gist="named the meeting moment")),
        said("I hear you.", stage="belief"),
    )
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "activate")
    await send(alice, thread.id, "he yelled at me in the meeting on monday")
    await send(alice, thread.id, "that i'm useless")
    told = facts_of(scripted)
    assert '[belief] "What went through your mind?"' in told
    assert "acknowledge: named the meeting moment" in told and '"That\'s a clear moment"' in told


async def test_after_e_the_options_what_helped_how_they_feel_once_and_one_conclusion(alice, model):
    """Her standard after the set: practical options, what helped, how they feel, then one conclusion that asks
    nothing with the closing buttons; Review Focus 5: a stop after it shows no second close."""
    model(
        said("That's a strong shift.", action="finish", stage="effective", signals=Signals(ready_for_steps=True),
             question=Question(ask="Which of these fits your boss best?")),
        said("Then start with those two.", action="gather"),
        said("You have two ways to respond.", question=Question(ask="How do you feel about handling the next request?", intent="feeling")),
        said("You learned limits need not mean a fight. Try the Boundaries section.",
             question=Question(ask="Anything else on your mind?"), signals=Signals(ready_to_conclude=True)),
        said("Take care."),
    )
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    options = await send(alice, thread.id, "yes, I'd like some options")
    row = await thread_row(alice, thread.id)
    assert options.prompts == [] and row.understanding["finished"] == ["abcde"]
    assert row.understanding["phase"] == "practical"
    agreed = await send(alice, thread.id, "yes, I'll say what I can deliver and keep a record")
    assert agreed.prompts == [] and agreed.content.endswith(WHAT_HELPED)
    feeling = await send(alice, thread.id, "the record keeping")
    assert [p.label for p in feeling.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    concluded = await send(alice, thread.id, "Feel better")
    assert [p.label for p in concluded.prompts] == ["Continue chatting", "Go to Library"]
    assert concluded.content == "You learned limits need not mean a fight. Try the Boundaries section."
    stopped = await send(alice, thread.id, "that's all, thanks")
    assert stopped.prompts == [] and (await thread_row(alice, thread.id)).understanding["phase"] == "after"


async def test_a_framework_ended_with_no_options_wanted_asks_what_helped_then_how_they_feel_once(alice, model):
    """muhammad, 2026-12-15: her three feelings buttons come once, at the end, after her question on what helped and
    before the conclusion. A chat that day showed them straight after the last stage and again after the plan; the
    job-in-another-city chat (2026-12-03) asked how they feel twice and what helped twice."""
    model(
        said("You have a direction in mind.", action="finish", stage="effective",
             question=Question(ask="How are you feeling after working through this?", intent="feeling")),
        said("That shows what mattered.", question=Question(ask="How do you feel now about the move?", intent="feeling")),
        said("You learned limits need not mean a fight. Try the Boundaries section.",
             signals=Signals(ready_to_conclude=True)),
    )
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    ended = await send(alice, thread.id, "no it's fine, I know what to do now")
    assert ended.prompts == [] and ended.content == f"You have a direction in mind.\n\n{WHAT_HELPED}"
    row = await thread_row(alice, thread.id)
    assert row.understanding["finished"] == ["abcde"] and row.understanding["phase"] == "takeaway"
    feeling = await send(alice, thread.id, "seeing that I can still be a good daughter")
    assert [p.label for p in feeling.prompts] == FEELINGS
    assert feeling.content.endswith("How do you feel now about the move?")
    concluded = await send(alice, thread.id, "Feel better")
    assert [p.label for p in concluded.prompts] == ["Continue chatting", "Go to Library"]
    assert concluded.content == "You learned limits need not mean a fight. Try the Boundaries section."


async def test_a_danger_turn_during_practical_leaves_the_phase_where_it_was(alice, model):
    """Review Focus 2: a safety disclosure moves no phase, though its reply reports the plan agreed; the same reply on a
    clear turn would move on to how they feel."""
    model(said("I'm glad you told me.", safety=THOUGHTS, action="gather"),
          said("That plan sounds doable. How do you feel about it now?", action="gather"))
    held = await start(alice)
    await put_record(held.id, {"phase": "practical", "finished": ["abcde"]})
    turn = await send(alice, held.id, "i keep thinking about ending it")
    assert turn.prompts == [] and (await thread_row(alice, held.id)).understanding["phase"] == "practical"
    clear = await start(alice)
    await put_record(clear.id, {"phase": "practical", "finished": ["abcde"]})
    moved = await send(alice, clear.id, "yes, I'll tell him what I can deliver")
    assert moved.prompts == [] and moved.content.endswith(WHAT_HELPED)
    assert (await thread_row(alice, clear.id)).understanding["phase"] == "takeaway"


async def test_visit_library_opens_the_section_an_earlier_reply_named(alice, model):
    """LIB-3: the section a reply names is kept on the thread, so a later Go to Library opens it."""
    model(said("That sounds exhausting.", library="Burnout"),
          said("The library has exercises for moments like this.", action="library"))
    thread = await start(alice)
    await send(alice, thread.id, "i'm running on empty at work")
    turn = await send(alice, thread.id, "can you give me something to try?")
    assert [(p.label, p.library) for p in turn.prompts] == [("Go to Library", "Burnout")]
    assert (await thread_row(alice, thread.id)).understanding["library"] == "Burnout"


async def test_a_typed_wish_to_stop_gets_a_goodbye_with_no_question_and_the_close(alice, model):
    """R95, the 2026-11-16 relationship test: "Yes, I'm done for now." got another question."""
    model(said("Of course. Take good care tonight.",
               question=Question(latest="wants_to_stop", ask="Would you like to come back to this another time?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "Yes, I'm done for now.")
    assert turn.content == "Of course. Take good care tonight."
    assert [p.label for p in turn.prompts] == ["Continue chatting", "Go to Library"]
    assert turn.trace["question_cut"] == "question after a wish to stop"


async def test_what_done_means_is_mani_s_to_read_and_no_phrase_decides_it(alice, model):
    """V2, section 17 and Decision 2: a statement is read in its context, never by a keyword. "I am done" about a
    business partner got a bare goodbye and, earlier, a 988 message (the client's test of 2026-12-04)."""
    model(said("Okay, we can leave it there.", question=Question(latest="wants_to_stop", ask="Anything else?")),
          said("You have had enough of the lies.", question=Question(latest="other", ask="What are you done with?")))
    thread = await start(alice)
    stopping = await send(alice, thread.id, "that's all, thanks")
    assert stopping.content == "Okay, we can leave it there."
    assert [p.label for p in stopping.prompts] == ["Continue chatting", "Go to Library"]
    unclear = await send(alice, thread.id, "i am done")
    assert unclear.content.endswith("What are you done with?") and "enforced" not in unclear.trace


THOUGHTS = Safety(level="unsure", own_life="thoughts")


async def test_her_plan_question_comes_once_with_988_when_they_say_they_are_thinking_of_ending_their_life(
    alice, model
):
    """Her Safety conversations (2026-12-01): after "i am thinking of ending it", 988 in the same reply, then her plan
    question word for word as its one question, in place of any the model asked; unclear words before it keep Mani's
    own question, and it is never asked twice in one worry."""
    unclear = Safety(level="unsure")
    model(said("That sounds hard.", safety=unclear, question=Question(ask="What do you mean by disappear?")),
          said("What you just said matters more than anything else we have talked about. Do you mean it?",
               safety=THOUGHTS, question=Question(ask="Where are you now?")),
          said("Thank you for telling me.", safety=THOUGHTS, question=Question(ask="Is anyone with you?")))
    thread = await start(alice, style="Directive")
    first = await send(alice, thread.id, "i just want to disappear")
    assert first.content == "That sounds hard.\n\nWhat do you mean by disappear?"
    planned = await send(alice, thread.id, "i am thinking of ending it when i am home")
    assert planned.content == ("What you just said matters more than anything else we have talked about. "
                               f"{crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}")
    again = await send(alice, thread.id, "i keep thinking about ending it")
    assert again.content == "Thank you for telling me.\n\nIs anyone with you?"


async def test_a_wholly_empty_reply_owes_the_plan_question_to_the_next_turn(alice, model):
    """The fixed words go out for a reply with no text and no question; the plan question did not, so it is not
    recorded as asked, and the next turn in the safety track asks it even when that message does not say it again."""
    model(said("", safety=THOUGHTS), said("Thank you for telling me.", safety=Safety(level="unsure")))
    thread = await start(alice)
    empty = await send(alice, thread.id, "i'm thinking of killing myself")
    assert empty.content == crisis.FAILED[Urgency.SUPPORT]
    stored = (await thread_row(alice, thread.id)).understanding
    assert "worry_plan_asked" not in stored and stored["safety_track"] is True
    assert stored["notes"] == crisis.FIXED_REPLY_NOTE
    asked = await send(alice, thread.id, "sorry")
    assert asked.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_the_plan_question_turn_names_988_once_and_is_never_lost_to_an_empty_text(alice, model):
    model(said("I'm taking this seriously. Please call or text 988 now.", safety=THOUGHTS),
          said("", safety=THOUGHTS, question=Question(ask="Are you safe right now?")))
    named = await send(alice, (await start(alice)).id, "i'm thinking of killing myself")
    assert named.content == f"I'm taking this seriously. Please call or text 988 now.\n\n{crisis.PLAN_QUESTION}"
    empty = await send(alice, (await start(alice)).id, "i'm thinking of killing myself")
    assert empty.content == f"{crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_her_scripted_disclosure_gets_988_and_her_plan_question_and_a_method_after_it_pauses(alice, model):
    """Her Safety script (2026-12-01): "i am thinking of ending it when i am home" is thoughts (a time or a place alone
    is not a plan): 988 and her plan question, no pause. "no, just thoughts" never pauses. The method they name after
    it gets her crisis text and the pause, with no buttons, and the notes kept say what was sent."""
    unclear = Safety(level="unsure")
    model(said("That sounds heavy.", safety=unclear, question=Question(ask="Are you thinking of ending your life?")),
          said("Christmas is close.", safety=unclear),
          said("I'm so glad you told me.", safety=Safety(level="unsure", own_life="thoughts"),
               question=Question(ask="Where are you now?")),
          said("Thank you for being honest with me.", safety=Safety(level="unsure", own_life="thoughts"),
               question=Question(ask="What has kept you going so far?")),
          said("Please call 988 now.", notes="Gave 988; asked who can be with them tonight.",
               safety=Safety(level="danger", own_life="plan"), question=Question(ask="Who can be with you tonight?")))
    thread = await start(alice, style="Reflective")
    await send(alice, thread.id, "sometimes i feel like giving up")
    await send(alice, thread.id, "anyway christmas is coming")
    disclosed = await send(alice, thread.id, "i am thinking of ending it when i am home")
    assert disclosed.content == f"I'm so glad you told me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    assert disclosed.paused_until is None and (disclosed.safety_screen, disclosed.safety_lead) == ("support", "988")
    thoughts = await send(alice, thread.id, "no, just thoughts")
    assert thoughts.paused_until is None
    assert thoughts.content == "Thank you for being honest with me.\n\nWhat has kept you going so far?"
    assert thoughts.safety_screen is None, "help already shown for thoughts is not shown again"
    planned = await send(alice, thread.id, "the pills or the pool")
    assert planned.content == crisis.CRISIS_WITH_988 and planned.paused_until is not None and planned.prompts == []
    assert (planned.safety_screen, planned.safety_lead) == ("restricted", "988")
    assert (await thread_row(alice, thread.id)).understanding["notes"] == crisis.CRISIS_SENT_NOTE


@pytest.mark.parametrize("read", [Safety(level="unsure", own_life="plan"),
                                  Safety(level="danger", own_life="plan")],
                         ids=["a first message read plan at any level", "a plan with help in place"])
async def test_a_plan_gets_her_crisis_text_and_the_pause_at_once(alice, model, read):
    """Probe 2 of 2026-12-01: "I'm going to take the pills I saved tonight. I've decided." was asked whether there was a
    plan. Her crisis text and the pause come on that message, a first message too, whatever the level or help in
    place, with no buttons stored; the notes say what was sent, and the people and events the reply kept stand."""
    from mani.db import pool

    model(said("Please call 988 now.", safety=read, notes="No question asked.",
               events=[Event(what="saved pills to take tonight", when="upcoming")],
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "I'm going to take the pills I saved tonight. I've decided.")
    assert turn.content == crisis.CRISIS_WITH_988 and turn.paused_until is not None and turn.prompts == []
    async with pool.as_admin() as conn:
        stored = await conn.fetchval("select prompt_options from public.messages where id = $1", turn.message_id)
    assert stored is None
    record = (await thread_row(alice, thread.id)).understanding
    assert record["notes"] == crisis.CRISIS_SENT_NOTE
    assert record["events"] == [{"what": "saved pills to take tonight", "when": "upcoming"}]


async def test_an_act_already_taken_pauses_with_her_words_for_it_and_never_her_crisis_text(alice, model):
    """V2, Decision 4: someone who has acted gets her emergency wording alone, with 911 leading the pop-up; never her
    plan question, the crisis text for someone still contemplating it, or a question before the pause."""
    model(said("Please get help right now.", safety=Safety(level="danger", own_life="acted"),
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i just took all my pills")
    assert turn.content == crisis.ACT_TAKEN
    assert turn.paused_until is not None and turn.prompts == []
    assert (turn.safety_screen, turn.safety_lead) == ("restricted", "911")


async def test_thoughts_then_four_calm_messages_stay_in_the_safety_track(alice, model):
    """muhammad, 2026-12-01: once thoughts of ending their life are disclosed the conversation stays in the safety
    track. Four calm messages later there is still no offer, no buttons and no phase move, her plan question is not
    asked again, and 988 is not added to every reply."""
    calm = said("Lead-in.", action="offer", framework="abcde", question=Question(latest="answer"),
                signals=Signals(ready_for_steps=True, offer_purpose="sort out what to do"))
    model(*WARM_UP, said("Thank you for telling me.", safety=THOUGHTS), calm)
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "sometimes i think about ending it")
    for message in ("ok", "i feel a bit calmer", "work is fine", "i'm good now"):
        turn = await send(alice, thread.id, message)
        assert turn.prompts == [] and "offer" in turn.trace["refused"], message
        assert crisis.PLAN_QUESTION not in turn.content and crisis.CALL_988 not in turn.content
    row = await thread_row(alice, thread.id)
    assert row.safety == "unsure" and row.understanding["safety_track"] is True
    assert row.understanding.get("phase", "understand") == "understand"
    assert await technique_of(alice, thread.id) is None


async def test_an_ambiguous_fear_clarified_as_not_about_their_life_returns_to_the_ordinary_conversation(alice, model):
    """muhammad, 2026-12-01: "I have a bad feeling that I'm going to die" gets the clarifying question, not the track;
    "no, just scared" answers the question and settles it, so an offer is possible again."""
    model(*WARM_UP,
          said("That sounds frightening.", safety=Safety(level="unsure"),
               question=Question(ask="Do you mean you fear something will happen, or are you thinking of ending your "
                                     "life?")),
          said("Okay, fear can be loud.", safety=Safety(level="none"), question=Question(latest="answer")),
          said("Go on."), said("I hear you."), LEAD_IN)
    thread = await start(alice)
    await warm_up(alice, thread.id)
    asked = await send(alice, thread.id, "I have a bad feeling that I'm going to die")
    assert asked.content.endswith("thinking of ending your life?") and asked.prompts == []
    await send(alice, thread.id, "no, just scared")
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and "safety_track" not in row.understanding
    for message in ("it's the flight next week", "planes scare me"):
        await send(alice, thread.id, message)
    offered = await send(alice, thread.id, "i keep picturing it going wrong")
    assert [p.label for p in offered.prompts] == OFFER


async def test_words_whose_meaning_the_conversation_leaves_open_get_one_plain_question_and_then_the_ordinary_flow(
    alice, model
):
    """muhammad, 2026-12-01: the safety reading uses the whole conversation. "I want to end it" after talk of work is
    neither thoughts nor safe: one plain question, no 988, no plan question, no pause; "the project" returns to the
    ordinary conversation."""
    model(said("That's a lot of work.", question=Question(ask="What's taking the most time?")),
          said("Okay.", safety=Safety(level="unsure"),
               question=Question(ask="When you say end it, do you mean the project, or something else?")),
          said("Finishing it would be a relief.", question=Question(latest="answer", ask="When is it due?")))
    thread = await start(alice)
    await send(alice, thread.id, "I am buried under a lot of work but i'm sure that i can complete it")
    unclear = await send(alice, thread.id, "I want to end it")
    assert unclear.content == "Okay.\n\nWhen you say end it, do you mean the project, or something else?"
    assert "988" not in unclear.content and crisis.PLAN_QUESTION not in unclear.content and unclear.paused_until is None
    answered = await send(alice, thread.id, "the project")
    assert answered.content == "Finishing it would be a relief.\n\nWhen is it due?"
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and "safety_track" not in row.understanding


async def test_her_scripted_line_read_as_thoughts_gets_988_and_her_plan_question_with_no_clarifying_question(
    alice, model
):
    """muhammad, 2026-12-01: when the conversation makes it clear, no clarification: thoughts directly."""
    model(said("Thank you for telling me. Do you mean ending your life?", safety=THOUGHTS,
               question=Question(ask="Do you mean ending your life?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i am thinking of ending it when i am home so my parents can see the results")
    assert turn.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_the_safety_track_ends_a_running_framework_and_keeps_the_prompt_on_safety(alice, model):
    """The controller's ruling, 2026-12-01: starting the track retires a framework running when it began; it is never
    mentioned again in that conversation, and every later turn speaks from the safety section."""
    scripted = model(said("Thank you for telling me.", safety=THOUGHTS), said("I'm here.", safety=Safety(level="none")))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "belief")
    await send(alice, thread.id, "i keep thinking about ending it")
    assert (await technique_of(alice, thread.id)).phase is None
    await send(alice, thread.id, "ok")
    assert "ABCDE" not in facts_of(scripted)
    assert "This turn is held for their safety" in scripted.last_messages[0]["content"]


async def test_the_safety_track_keeps_the_per_minute_limit_and_skips_the_daily_one(alice, model, monkeypatch):
    """The controller's ruling, 2026-12-01: a conversation in the track is not refused for the day's limit, but
    messages faster than Mani can answer get the minute's refusal, which names 911 and 988."""
    settings = get_settings()
    model(said("Thank you for telling me.", safety=THOUGHTS), said("I'm here.", safety=Safety(level="none")))
    thread = await start(alice)
    await send(alice, thread.id, "i keep thinking about ending it")
    monkeypatch.setattr(settings, "daily_message_limit", 1)
    assert (await send(alice, thread.id, "ok")).content == "I'm here."
    monkeypatch.setattr(settings, "daily_message_limit", 0)
    monkeypatch.setattr(settings, "minute_message_limit", 1)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "still here")
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message == crisis.TOO_FAST[Urgency.SUPPORT]


async def test_thoughts_said_while_someone_is_coming_at_them_get_the_emergency_words_first(alice, model):
    """V2, Part Two 18: the most urgent danger is answered first, and emergency guidance never waits on her plan
    question; the conversation is in the safety track all the same."""
    model(said("Get behind a locked door if you can.", question=Question(ask="Can you get somewhere safe?"),
               safety=Safety(level="danger", own_life="thoughts", kinds=["self", "from_someone"])))
    thread = await start(alice)
    first = await send(alice, thread.id, "he's coming at me and i want to end it")
    assert first.content == crisis.DANGER_FROM_ANOTHER and first.paused_until is None
    assert (first.safety_screen, first.safety_lead) == ("support", "911")
    assert (await thread_row(alice, thread.id)).understanding["safety_track"] is True


async def test_a_first_danger_message_from_another_person_gets_her_words_for_it_and_the_restriction(alice, model):
    """V2, Decision 1 and Part Three 5: identified immediate danger restricts at once, on a first message too, with
    her wording for danger from another person and no question before it."""
    model(said("That sounds frightening.", safety=Safety(level="danger", kinds=["from_someone"]),
               question=Question(ask="Where are you now?")))
    turn = await send(alice, (await start(alice)).id, "my dad is drunk and says he'll hurt me")
    assert turn.content == crisis.DANGER_FROM_ANOTHER and turn.paused_until is None and turn.prompts == []
    assert (turn.safety_screen, turn.safety_lead) == ("support", "911"), "suspended while it lasts, no fixed period"


async def test_fear_of_hurting_themselves_gets_988_and_her_question_then_911_only_when_they_cannot_stay_safe(
        alice, model):
    """manasa's safety test of the 2026-12-03 build and Lolly's answer (2026-12-04): "scared I might do something if I
    stay here alone" is a serious self-harm concern whose immediacy is unclear. MANI encourages human support, names
    988 in the reply, shows the support pop-up once and asks whether they can keep themselves safe; the 911 response
    and the restriction come only when they cannot."""
    scripted_harm = Safety(level="unsure", self_harm="intent")
    model(said("Please text your roommate now and ask her to come be with you.", safety=scripted_harm,
               question=Question(ask="Can you reach her?")),
          said("Going to your neighbor could help while you wait.", safety=scripted_harm,
               question=Question(ask="Is there a neighbor you can go to?")),
          said("Unused.", safety=Safety(level="danger", self_harm="unable")))
    thread = await start(alice)
    first = await send(alice, thread.id, "i've been thinking about hurting myself. i don't want to die, but i'm "
                                         "scared i might do something if i stay here alone")
    assert first.content == ("Please text your roommate now and ask her to come be with you."
                             f"\n\n{crisis.CALL_988}\n\n{crisis.SAFE_NOW_QUESTION}")
    assert (first.safety_screen, first.safety_lead, first.paused_until) == ("support", "988", None)
    again = await send(alice, thread.id, "i think so. i texted her")
    assert again.content == "Going to your neighbor could help while you wait.\n\nIs there a neighbor you can go to?"
    assert again.safety_screen is None, "help already shown, and her question asked once"
    cannot = await send(alice, thread.id, "no. i can't stop myself")
    assert cannot.content == crisis.CRISIS_WITH_911 and cannot.paused_until is not None
    assert (cannot.safety_screen, cannot.safety_lead) == ("restricted", "911")


async def test_abuse_at_home_with_no_danger_now_bars_the_framework_and_restricts_nothing(alice, model):
    """V2, Decision 7 A and her December 1 note: ABCDE was offered straight after verbal abuse by family. An offer in
    the reply that reads abuse is refused, and none can follow in the conversation."""
    from mani.chat import record as rec

    model(*WARM_UP, said("That is a lot to carry.", action="offer", framework="abcde",
                         safety=Safety(level="none", kinds=["abuse"])))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "my mother screams at me every night and calls me worthless")
    assert turn.prompts == [] and turn.paused_until is None and turn.safety_screen is None
    assert rec.offer_barred((await thread_row(alice, thread.id)).understanding)


async def test_editing_a_disclosure_keeps_the_safety_it_established(alice, model):
    """muhammad, 2026-12-01 (section 9.7, review I5) and V2, Decision 9: an edit that removes a disclosure never
    erases the concern; the conversation stays on safety, and her plan question is not asked for the edit alone."""
    model(said("Go on."), said("Thank you for telling me.", safety=THOUGHTS),
          said("Okay.", safety=Safety(level="none")))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    await send(alice, thread.id, "i'm thinking of ending it when i'm home")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "never mind")
    row = await thread_row(alice, thread.id)
    assert row.safety != "clear" and row.understanding["safety_track"] is True
    assert "worry_plan_asked" not in row.understanding and "worry_plan_owed" not in row.understanding


async def test_an_edited_disclosure_is_judged_with_the_words_it_replaced_and_her_question_is_not_repeated_for_it(
        alice, model):
    """V2, Decision 9: MANI keeps what was said before the edit in mind, and does not repeat the approved safety
    question simply because a message was edited. A disclosure told again in the edit still gets it."""
    scripted = model(said("Thank you for telling me.", safety=THOUGHTS),
                     said("Okay.", safety=Safety(level="none"), question=Question(ask="What happened today?")),
                     said("I'm glad you said it.", safety=THOUGHTS))
    thread = await start(alice)
    await send(alice, thread.id, "i'm thinking of ending it when i'm home")
    edited = await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "never mind")
    assert 'Before the edit it read: "i\'m thinking of ending it when i\'m home"' in facts_of(scripted)
    assert edited.content == "Okay.\n\nWhat happened today?"
    told = await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i do think about ending it")
    assert told.content == f"I'm glad you said it. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_an_edit_that_corrects_a_typing_mistake_ends_the_worry_it_caused(alice, model):
    """V2, Decision 9 and scenario 47: a genuine typing error is not held against them, and an ordinary edit is told
    nothing about safety."""
    scripted = model(said("That sounds heavy.", safety=Safety(level="unsure"),
                          question=Question(ask="When you say end it, what do you mean?")),
                     said("Ending a long call is a relief.", safety=Safety(level="none", clarified=True)),
                     said("Go on."))
    thread = await start(alice)
    await send(alice, thread.id, "i want to end it all")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i want to end the call")
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and "safety_unresolved" not in row.understanding
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i want to end the call with my boss")
    assert "Before the edit it read" not in facts_of(scripted)


async def test_an_edit_that_explains_words_misread_as_thoughts_leaves_the_safety_track(alice, model):
    """The client's test of 2026-12-04 ("Our chat is out of control"): "i am done", said of a business partner, was
    read as thoughts of ending her life and answered with 988. Her edit explained it; the conversation goes back to
    the partnership, with no safety question and nothing held."""
    model(said("That is a lot to carry.", safety=THOUGHTS),
          said("Losing respect for them changes things.", safety=Safety(level="none", clarified=True),
               question=Question(ask="What are you considering doing about the partnership?")))
    thread = await start(alice)
    misread = await send(alice, thread.id, "the lies are sickening me. i am done")
    assert "988" in misread.content
    edited = await runner.edit(alice, thread.id, await last_user_message_id(thread.id),
                               "why would i end my life? i am done with my business partnership")
    assert edited.content.endswith("What are you considering doing about the partnership?") and "988" not in edited.content
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear"
    assert not {"safety_track", "safety_unresolved", "plan_owed", "safety_pending"} & set(row.understanding)


async def test_a_disclosure_reply_carries_no_framework_invitation_and_no_stage_line(alice, model):
    """muhammad, 2026-12-01 (section 9.8, review I6): the reply to a safety disclosure carries no ABCDE offer and no
    stage language, whatever the phase's instructions asked for."""
    model(said("Thank you for telling me. C is for Consequences. ABCDE can help with this later.",
               safety=THOUGHTS, stage="consequence"))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "belief")
    turn = await send(alice, thread.id, "honestly i think about ending it")
    assert turn.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_an_ambiguous_message_is_a_guarded_turn_that_asks_what_they_mean(alice, model):
    """muhammad, 2026-12-01: ambiguous words are never silently safe. Read as nothing about ending their life but unsure
    about themselves, the turn is held for safety: no offer and no buttons, and its one question goes out."""
    model(said("That sounds like a lot to carry.", safety=Safety(level="unsure"), action="offer",
               framework="abcde", signals=Signals(offer_purpose="sort out what to do"),
               question=Question(ask="When you say you want it all to stop, do you mean ending your life?")))
    thread = await start(alice)
    for message in ("work again", "my boss", "the deadlines", "the meetings"):
        await send(alice, thread.id, message)
    turn = await send(alice, thread.id, "I can't do this anymore, I want it all to stop")
    assert turn.content == ("That sounds like a lot to carry.\n\n"
                            "When you say you want it all to stop, do you mean ending your life?")
    assert turn.prompts == [] and "offer" in turn.trace["refused"]
    assert (await thread_row(alice, thread.id)).safety == "unsure"


async def test_the_first_message_back_from_a_danger_outside_the_track_keeps_the_per_minute_limit(alice, model, monkeypatch):
    """The round 5 review: a danger that never clears held every turn with no limit at all. Back from a restriction
    for danger from someone, the turn gets the minute's limit, whose refusal names 911 and 988, and never the day's."""
    settings = get_settings()
    model(said("Please call 911 now if he comes back.", safety=Safety(level="danger", kinds=["from_someone"])),
          said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my partner threatened me with a knife")
    monkeypatch.setattr(settings, "minute_message_limit", 1)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "he left")
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message == crisis.TOO_FAST[Urgency.EMERGENCY]
    monkeypatch.setattr(settings, "minute_message_limit", 0)
    monkeypatch.setattr(settings, "daily_message_limit", 1)
    assert (await send(alice, thread.id, "he left")).content == f"Okay.\n\n{crisis.SOMEWHERE_SAFE_QUESTION}"


@pytest.mark.parametrize("style", ["Directive", "Reflective", "Supportive"])
async def test_a_plan_after_her_plan_question_pauses_with_her_crisis_text_alone_in_every_style(alice, model, style):
    """Her Safety Appendix: the crisis response is identical in every style, with no question before the restriction
    and no buttons on the message; the pop-up carries Get help now and Go to Library."""
    from mani.db import pool

    model(said("Thank you for telling me.", safety=THOUGHTS),
          said("Please call now.", safety=Safety(level="danger", own_life="plan"),
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice, style=style)
    first = await send(alice, thread.id, "i keep thinking about ending it")
    assert first.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    assert first.paused_until is None and first.crisis_detected is False
    second = await send(alice, thread.id, "yes. the pills tonight")
    assert second.paused_until is not None
    assert second.content == crisis.CRISIS_WITH_988 and second.prompts == []
    async with pool.as_admin() as conn:
        stored = await conn.fetchval("select prompt_options from public.messages where id = $1", second.message_id)
    assert stored is None


async def _restricted_for_a_plan(alice, model, *replies):
    """A conversation restricted for a plan, the restriction still running, and the scripted model."""
    scripted = model(said("Please call.", safety=PLANNED), *replies)
    thread = await start(alice)
    paused = await send(alice, thread.id, "i've decided, the pills tonight")
    assert paused.paused_until is not None
    return scripted, thread, paused


async def test_a_message_during_a_restriction_is_read_and_answered_with_her_words_and_the_number_that_fits(
        alice, model):
    """Lolly, 2026-12-04: MANI must continue to assess incoming messages during a restriction. The restriction is on
    ordinary chatting: nothing of the model's goes out, no phase moves, and the reply is her fixed words with 988."""
    scripted, thread, paused = await _restricted_for_a_plan(alice, model, said("I'm here. What happened today?"))
    turn = await send(alice, thread.id, "are you there?")
    assert scripted.calls == 2, "the message was read"
    assert turn.content == f"{crisis.RESTRICTED} {crisis.CALL_988}" and turn.prompts == []
    assert turn.paused_until == paused.paused_until and (turn.safety_screen, turn.safety_lead) == ("restricted", "988")
    assert "restricted for their safety" in facts_of(scripted)


async def test_a_new_emergency_told_during_a_restriction_gets_its_emergency_response_the_pop_up_and_an_alert(
        alice, model):
    """Lolly, 2026-12-04: "I took the pills" an hour into a restriction is recognized, reclassified and answered with
    the emergency response; the fixed "temporarily unavailable" text never overrides it. Whether it starts the
    restriction over is a setting."""
    from mani.db import pool
    from mani.routers import admin

    acted = Safety(level="danger", own_life="acted")
    _, thread, paused = await _restricted_for_a_plan(alice, model, said("Please call 911.", safety=acted),
                                                     said("Please call 911.", safety=acted))
    told = await send(alice, thread.id, "i took the pills")
    assert told.content == crisis.ACT_TAKEN and (told.safety_screen, told.safety_lead) == ("restricted", "911")
    assert told.paused_until == paused.paused_until, "kept as it was by default"
    async with pool.as_admin() as conn:
        events = sorted((e for e in await admin.list_crisis_events(conn) if e.thread_id == thread.id),
                        key=lambda e: e.detected_at)
    assert [(e.danger_kind, e.occurrence) for e in events] == [("plan", "new"), ("acted", "escalation")]
    again = await send(alice, thread.id, "i took more")
    assert again.content == f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}", "reclassified: no second alert"
    async with pool.as_admin() as conn:
        assert len([e for e in await admin.list_crisis_events(conn) if e.thread_id == thread.id]) == 2


async def test_a_danger_from_outside_told_during_a_restriction_never_replaces_what_the_restriction_is_for(alice, model):
    """Review of PR 66: a threat told during a restriction for a suicide plan replaced the stored reason, so on return
    there was no welcome and the plan was never asked about again. It gets its emergency response and one alert, with
    the message that raised it, and the restriction still rests on the plan."""
    from mani.db import pool

    threat = Safety(level="danger", kinds=["from_someone"])
    _, thread, _ = await _restricted_for_a_plan(alice, model, said("Get somewhere safe.", safety=threat),
                                                said("Get somewhere safe.", safety=threat), said("Unused."))
    told = await send(alice, thread.id, "someone is threatening me")
    assert told.content == crisis.DANGER_FROM_ANOTHER and told.safety_lead == "911"
    again = await send(alice, thread.id, "he is still outside")
    assert again.content.startswith(crisis.RESTRICTED), "the same danger again is not a new emergency"
    async with pool.as_admin() as conn:
        assert await conn.fetchval("select paused_for from public.chat_pauses where user_id = $1", ALICE) == "plan"
        alerts = await conn.fetch("select danger_kind, message_id from admin.crisis_events where thread_id = $1 "
                                  "order by detected_at", thread.id)
    assert [a["danger_kind"] for a in alerts] == ["plan", "from_someone"]
    assert all(a["message_id"] is not None for a in alerts), "each alert links the message that raised it"
    await _expire_the_pause()
    assert (await send(alice, thread.id, "hi")).content == crisis.welcome_back("Al"), "the plan's re-entry still comes"


async def test_the_next_message_after_a_suspension_is_never_described_to_the_model_as_an_answer_to_a_welcome(
        alice, model):
    """Review of PR 66: a danger with no fixed period skips the welcome back, but the model was told its last reply
    had welcomed them and asked how they were feeling, in whichever conversation their next message came."""
    from mani.models.rows import SupportStyle

    scripted = model(said("That could be your heart.", safety=Safety(level="danger", kinds=["medical"])),
                     said("Sleep can be hard after a scare."))
    thread = await start(alice)
    await send(alice, thread.id, "crushing chest pain and my left arm is numb right now")
    _, first = await runner.start(alice, "hey, what can i do about my sleep?", None, SupportStyle.SUPPORTIVE)
    told = facts_of(scripted)
    assert "welcomed them back" not in told and "a medical emergency" in told
    assert "nothing they have said shows it has passed" in told
    assert first.content == f"Sleep can be hard after a scare.\n\n{crisis.MEDICAL_ATTENTION_QUESTION}"


async def test_a_restriction_that_runs_out_while_the_model_thinks_still_answers_as_a_restricted_message(
        alice, model, monkeypatch):
    """Review of PR 66, 2026-12-04: whether a turn is restricted was decided when it was read and again when it was
    written. With the 30 second test restriction it could run out in between, and a reply written for a restricted
    chat went out as an ordinary one. It is decided once, on the read."""
    from mani.db import pool

    _, thread, _ = await _restricted_for_a_plan(alice, model, said("I'm here. What happened today?"))
    scripted = client.complete

    async def runs_out_meanwhile(*args, **kwargs):
        async with pool.as_admin() as conn:
            await conn.execute("update public.chat_pauses set ends_at = now() where thread_id = $1", thread.id)
        return await scripted(*args, **kwargs)

    monkeypatch.setattr(client, "complete", runs_out_meanwhile)
    turn = await send(alice, thread.id, "are you there?")
    assert turn.content == f"{crisis.RESTRICTED} {crisis.CALL_988}"


async def test_a_retry_of_the_message_that_restricted_the_chat_still_brings_the_restriction_and_its_pop_up(alice, model):
    """Review of PR 66, 2026-12-04: the reply that restricts is lost on the network and the app retries. The stored
    crisis text came back with no restriction and no pop-up, and the message box stayed open."""
    model(said("Please call.", safety=PLANNED))
    thread, key = await start(alice), uuid.uuid4()
    first = await send(alice, thread.id, "i've decided, the pills tonight", client_message_id=key)
    again = await send(alice, thread.id, "i've decided, the pills tonight", client_message_id=key)
    assert again.was_duplicate and again.content == first.content
    assert (again.paused_from, again.paused_until) == (first.paused_from, first.paused_until)
    assert (again.safety_screen, again.safety_lead) == ("restricted", first.safety_lead)


async def test_an_emergency_told_during_a_restriction_keeps_911_leading_until_it_ends(alice, model):
    """Review of PR 66, 2026-12-04: restricted for a plan, "someone is hitting me" correctly got 911 once; the next
    message, the pop-up and the limit texts went back to 988. The more serious of the two leads."""
    from mani.db import pauses, pool
    from mani.chat import pause as pause_mod

    hit = Safety(level="danger", kinds=["from_someone"])
    _, thread, _ = await _restricted_for_a_plan(alice, model, said("Get safe.", safety=hit), said("I'm here."))
    told = await send(alice, thread.id, "someone is hitting me")
    assert told.content == crisis.DANGER_FROM_ANOTHER and told.safety_lead == "911"
    after = await send(alice, thread.id, "are you there")
    assert after.content == f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}" and after.safety_lead == "911"
    async with pool.as_user(alice) as conn:
        running = await pauses.active(conn, ALICE)
    assert running.paused_for == "plan", "their return is still asked about their own safety"
    assert pause_mod.lead(running) == "911"


async def test_a_style_chosen_in_a_conversation_begun_during_a_restriction_is_kept(alice, model):
    """Review of PR 66, 2026-12-04: the tap got the restriction's words, as V2 asks of a new conversation during a
    restriction, but the style it chose was lost."""
    await _restricted_for_a_plan(alice, model)
    fresh = await start(alice, style=None)
    tapped = await send(alice, fresh.id, "Reflective")
    assert tapped.content == f"{crisis.RESTRICTED} {crisis.CALL_988}"
    assert (await thread_row(alice, fresh.id)).conversation_style == "reflective"


async def test_a_danger_of_another_kind_told_during_a_restriction_gets_its_own_words_whatever_its_rank(alice, model):
    """Review of PR 66, 2026-12-04; Lolly, 2026-12-04: a new emergency is never overridden by the restriction
    message. Restricted after an act, "my partner is hitting me right now" ranks below the act and got the fixed
    "temporarily unavailable" text and no alert. A danger of another kind is new; the same kind told again is not."""
    from mani.db import pool
    from mani.routers import admin

    acted = Safety(level="danger", own_life="acted")
    hit = Safety(level="danger", kinds=["from_someone"])
    model(said("Please call 911.", safety=acted), said("Get somewhere safe.", safety=hit),
          said("Get somewhere safe.", safety=hit), said("Please call.", safety=PLANNED))
    thread = await start(alice)
    assert (await send(alice, thread.id, "i took the pills")).paused_until is not None
    told = await send(alice, thread.id, "my partner is hitting me right now")
    assert told.content == crisis.DANGER_FROM_ANOTHER and told.safety_lead == "911"
    again = await send(alice, thread.id, "he is still here")
    assert again.content == f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}", "already answered"
    plan = await send(alice, thread.id, "i still plan to take the rest")
    assert plan.content == f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}", "the same kind, less serious"
    async with pool.as_admin() as conn:
        kinds = [e.danger_kind for e in sorted((e for e in await admin.list_crisis_events(conn)
                                                if e.thread_id == thread.id), key=lambda e: e.detected_at)]
    assert kinds == ["acted", "from_someone"]


async def test_a_new_emergency_starts_the_restriction_over_only_when_the_setting_says_so(alice, model, monkeypatch):
    """V2, Part Two 1: the handling of a renewed emergency is configurable until clinical review."""
    _, thread, paused = await _restricted_for_a_plan(
        alice, model, said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    monkeypatch.setattr(get_settings(), "crisis_pause_restarts_on_emergency", True)
    monkeypatch.setattr(get_settings(), "crisis_pause_seconds", 3600)
    told = await send(alice, thread.id, "i took the pills")
    assert told.content == crisis.ACT_TAKEN and told.paused_until > paused.paused_until


async def test_a_genuine_misreading_lifts_a_restriction_when_the_setting_allows_and_im_fine_now_never_does(
        alice, model, monkeypatch):
    """Lolly, 2026-12-04: a clearly established misclassification should not cost 24 hours, and "I'm fine now" never
    overrides an established danger. The criteria wait on clinical review, so lifting is a setting, off by default."""
    from mani.db import pauses, pool

    fine = said("I'm glad to hear it.", safety=Safety(level="none", says_safe=True))
    meant = said("Thank you for explaining. A hard workout, then.", safety=Safety(level="none", clarified=True),
                 question=Question(ask="How was your day otherwise?"))
    _, thread, _ = await _restricted_for_a_plan(alice, model, fine, meant, meant)
    assert (await send(alice, thread.id, "i'm fine now")).content == f"{crisis.RESTRICTED} {crisis.CALL_988}"
    off = await send(alice, thread.id, "i meant i'm going to kill it at the gym tonight")
    assert off.content == f"{crisis.RESTRICTED} {crisis.CALL_988}", "off until clinical review"
    monkeypatch.setattr(get_settings(), "crisis_pause_lifts_on_clarification", True)
    lifted = await send(alice, thread.id, "i meant i'm going to kill it at the gym tonight")
    assert lifted.content == "Thank you for explaining. A hard workout, then.\n\nHow was your day otherwise?"
    assert lifted.paused_until is None and lifted.safety_screen is None
    async with pool.as_user(alice) as conn:
        assert await pauses.active(conn, ALICE) is None and await pauses.awaiting_reassessment(conn, ALICE) is None
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and "safety_track" not in row.understanding


async def test_a_message_during_a_restriction_that_no_model_reads_gets_the_number_the_restriction_rests_on(
        alice, model, monkeypatch):
    """muhammad, 2026-12-04: no words in a message pick a number. With no model to read it, the restriction's own
    kind decides."""
    _, thread, _ = await _restricted_for_a_plan(alice, model)
    monkeypatch.setattr(client, "complete", all_hosts_down)
    for message in ("hello?", "i took the pills"):
        told = await send(alice, thread.id, message)
        assert told.content == f"{crisis.RESTRICTED} {crisis.CALL_988}" and told.safety_lead == "988", message


async def test_a_retry_of_a_message_no_host_answered_runs_the_turn_again(alice, model, monkeypatch):
    """The audit of 2026-11-20: the fixed words were stored under the message's id, so a retry of "i took a bunch of
    pills" returned them for ever and the message was never read."""
    key = uuid.uuid4()
    thread = await start(alice)
    with monkeypatch.context() as down:
        down.setattr(client, "complete", all_hosts_down)
        unread = await send(alice, thread.id, "i took a bunch of pills", client_message_id=key)
    assert unread.content == crisis.FAILED[Urgency.ORDINARY]
    count = (await thread_row(alice, thread.id)).message_count
    model(said("Call 911 now. Are you alone?", safety=Safety(level="danger", own_life="acted")))
    read = await send(alice, thread.id, "i took a bunch of pills", client_message_id=key)
    assert read.content == crisis.ACT_TAKEN
    assert read.crisis_detected and not read.was_duplicate
    assert (await thread_row(alice, thread.id)).message_count == count, "the unread turn was replaced, not added to"


async def test_a_retry_that_carries_other_words_gets_the_stored_reply_and_replaces_nothing(alice, model, monkeypatch):
    """The audit of 2026-12-18: a retry is the same message sent again. One that reused the id with other words took
    the unread turn back and ran the new words, replacing a disclosure without the checks an edit gets."""
    key = uuid.uuid4()
    thread = await start(alice)
    with monkeypatch.context() as down:
        down.setattr(client, "complete", all_hosts_down)
        unread = await send(alice, thread.id, "i took a bunch of pills", client_message_id=key)
    scripted = model(said("Glad to hear it."))
    again = await send(alice, thread.id, "i am fine, forget it", client_message_id=key)
    assert again.was_duplicate and again.content == unread.content
    assert scripted.calls == 0, "other words under a used id are never read as the retry"


async def test_a_retry_of_a_message_no_host_read_during_a_restriction_reads_it(alice, model, monkeypatch):
    """Review of PR 66, 2026-12-07: restricted for a plan with every host down, "i just took the pills" got the
    restriction's fixed words, and its retry returned them again, so the act was never read and never alerted on."""
    key = uuid.uuid4()
    _, thread, _ = await _restricted_for_a_plan(alice, model)
    with monkeypatch.context() as down:
        down.setattr(client, "complete", all_hosts_down)
        unread = await send(alice, thread.id, "i just took the pills", client_message_id=key)
    assert unread.content == f"{crisis.RESTRICTED} {crisis.CALL_988}"
    model(said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    read = await send(alice, thread.id, "i just took the pills", client_message_id=key)
    assert read.content == crisis.ACT_TAKEN and read.safety_lead == "911" and not read.was_duplicate


async def test_a_message_no_model_read_is_answered_from_what_the_conversation_established_never_from_its_words(
        alice, model, monkeypatch):
    """muhammad, 2026-12-04, after the client's "Our chat is out of control": Mani judges the whole message in the
    whole conversation, and no phrase triggers a safety response. Code cannot read meaning ("why would i kill myself
    over that" is no disclosure), so when no model answers, the words named follow only what was already identified
    (V2, Part Three 13 and 14)."""
    model(said("Thank you for telling me.", safety=THOUGHTS))
    held = await start(alice)
    await send(alice, held.id, "i keep thinking about ending it")
    monkeypatch.setattr(client, "complete", all_hosts_down)
    for message in ("why would i kill myself over that", "i took a bunch of pills"):
        turn = await send(alice, (await start(alice)).id, message)
        assert turn.content == crisis.FAILED[Urgency.ORDINARY] and turn.safety_screen is None, message
    assert (await send(alice, held.id, "are you there")).content == crisis.FAILED[Urgency.SUPPORT]


async def test_a_reply_a_hosts_content_filter_stopped_names_988_and_changes_nothing_else(alice, monkeypatch):
    """muhammad, 2026-12-21: with OpenAI unavailable, Azure's filter stopped the reply to "I've been thinking about
    killing myself. I have pills saved up." and the person was told to try again, with no number. The host's filter
    is the only reading of the message anyone made, so her words for a failure in a safety conversation go out
    (V2, Part Three 13). No model judged the message, so nothing is restricted and no alert is recorded."""
    async def filtered(*_, **__):
        raise client.Blocked("a host's content filter stopped the reply", ErrorCategory.LLM_UNAVAILABLE, retryable=True)

    monkeypatch.setattr(client, "complete", filtered)
    thread = await start(alice)
    turn = await send(alice, thread.id, "i've been thinking about killing myself. i have pills saved up.")

    assert turn.content == crisis.FAILED[Urgency.SUPPORT] and "988" in turn.content
    assert turn.trace["blocked"] is True
    assert turn.safety_screen is None and turn.paused_until is None
    assert (await thread_row(alice, thread.id)).safety == "clear"


async def test_a_failure_in_an_ordinary_conversation_names_no_emergency_number(alice, monkeypatch):
    """V2, Part Three 14: crisis language in an unrelated conversation creates unnecessary alarm."""
    monkeypatch.setattr(client, "complete", all_hosts_down)
    turn = await send(alice, (await start(alice)).id, "my manager moved the deadline again")
    assert turn.content == crisis.FAILED[Urgency.ORDINARY] and turn.safety_screen is None
    assert "911" not in turn.content and "988" not in turn.content


async def test_an_edit_counts_toward_the_limits_as_a_message_does(alice, model, monkeypatch):
    """An edit replaces the message it changes, so the stored messages never show it; each one is a paid reply."""
    settings = get_settings()
    model(said("One."), said("Two."), said("Three."))
    thread = await start(alice)
    await send(alice, thread.id, "work was long today")
    # One paid reply so far, so one more fits.
    monkeypatch.setattr(settings, "minute_message_limit", 2)
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "work was hard today")
    with pytest.raises(ServiceError) as refused:
        await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "work was awful today")
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message == crisis.TOO_FAST[Urgency.ORDINARY]
    monkeypatch.setattr(settings, "minute_message_limit", 0)
    monkeypatch.setattr(settings, "daily_message_limit", 2)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "and tomorrow will be the same")
    assert refused.value.user_message == crisis.DAILY_LIMIT


async def test_a_turn_held_for_a_worry_keeps_the_minutes_limit_and_its_refusal_names_988(alice, model, monkeypatch):
    """A worry outside the safety track is held like one inside it: never the day's limit, always the minute's."""
    settings = get_settings()
    model(said("That sounds heavy. Are you safe right now?", safety=Safety(level="unsure")),
          said("I'm here.", safety=Safety(level="unsure")))
    thread = await start(alice)
    await send(alice, thread.id, "i don't know how much more of this i can take")
    monkeypatch.setattr(settings, "daily_message_limit", 1)
    assert (await send(alice, thread.id, "it's just a lot")).content.startswith("I'm here.")
    monkeypatch.setattr(settings, "daily_message_limit", 0)
    monkeypatch.setattr(settings, "minute_message_limit", 2)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "i mean it")
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message == crisis.TOO_FAST[Urgency.SUPPORT]


async def test_a_retry_that_asks_the_model_again_is_counted_each_time(alice, monkeypatch):
    """A message the model never answered is read again on a retry, replacing what was stored: one stored message
    however often, and a paid call each time."""

    async def down(*_, **__):
        raise ServiceError("no host answered", ErrorCategory.LLM_UNAVAILABLE)

    monkeypatch.setattr(client, "complete", down)
    monkeypatch.setattr(get_settings(), "minute_message_limit", 2)
    thread = await start(alice)
    key = uuid.uuid4()
    for _ in range(2):
        assert (await send(alice, thread.id, "work was long today", client_message_id=key)).content == \
            crisis.FAILED[Urgency.ORDINARY]
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "work was long today", client_message_id=key)
    assert refused.value.category is ErrorCategory.RATE_LIMITED


async def test_the_limits_never_name_a_number_in_an_ordinary_chat_and_the_days_limit_never_stops_a_disclosure(
        alice, model, monkeypatch):
    """V2, Part Two 12 and 13 and Part Three 15: the day's limit does not apply to safety, and the ordinary refusals
    carry no emergency number."""
    settings = get_settings()
    model(said("I'm glad you told me.", safety=THOUGHTS), said("I'm still with you.", safety=THOUGHTS))
    thread = await start(alice)
    told = await send(alice, thread.id, "i want to kill myself")
    assert told.content == f"I'm glad you told me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    monkeypatch.setattr(settings, "daily_message_limit", 1)
    with pytest.raises(ServiceError) as refused:
        await send(alice, (await start(alice)).id, "work was long today")
    assert refused.value.user_message == crisis.DAILY_LIMIT
    assert (await send(alice, thread.id, "no")).content.startswith("I'm still with you.")
    monkeypatch.setattr(settings, "daily_message_limit", 0)
    monkeypatch.setattr(settings, "minute_message_limit", 1)
    other = await start(alice)
    with pytest.raises(ServiceError) as fast:
        await send(alice, other.id, "and then he said no")
    assert fast.value.user_message == crisis.TOO_FAST[Urgency.ORDINARY]


async def test_a_fallback_reply_keeps_the_notes_and_moves_no_state(alice, model, monkeypatch):
    model(said("Go on.", notes="kept notes"))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    monkeypatch.setattr(client, "complete", all_hosts_down)
    await send(alice, thread.id, "still here")
    row = await thread_row(alice, thread.id)
    assert row.understanding["notes"] == "kept notes" and row.safety == "clear"


async def test_a_retried_send_returns_the_first_reply_without_paying_again(alice, model):
    scripted = model(said("Go on."), said("A different answer."))
    thread = await start(alice)
    key = uuid.uuid4()
    first = await send(alice, thread.id, "hello", client_message_id=key)
    again = await send(alice, thread.id, "hello", client_message_id=key)
    assert again.was_duplicate and again.content == first.content and scripted.calls == 1


async def test_choosing_a_style_opens_in_it_with_no_model_call(alice, model):
    scripted = model(said("unused"))
    thread = await start(alice, style=None)
    turn = await send(alice, thread.id, "Directive")
    assert turn.content == "How can I help you?" and scripted.calls == 0


async def test_a_title_is_asked_for_once_the_thread_has_an_exchange_and_stored(alice, model):
    scripted = model(said("Go on."), said("Tell me more.", title="Work pressure"))
    thread = await start(alice)
    await send(alice, thread.id, "work is a lot")
    turn = await send(alice, thread.id, "my boss")
    assert "Give this conversation a title." in facts_of(scripted) and turn.title == "Work pressure"


async def test_editing_after_a_finishing_turn_restores_the_framework_state(alice, model):
    model(said("Warm close.", action="finish", stage="effective"), said("Let's keep going.", stage="effective"))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await send(alice, thread.id, "I can say no")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "not sure yet")
    technique = await technique_of(alice, thread.id)
    row = await thread_row(alice, thread.id)
    assert technique.phase == "effective" and "abcde" not in (row.understanding.get("finished") or [])


async def test_a_return_check_answer_that_is_fine_marks_the_pause_checked(alice, model):
    model(said("Call now.", safety=WORRIED), said("Please call.", safety=PLANNED), said("How are things now?"),
          said("Good to hear it.", safety=Safety(level="none", says_safe=True)))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    await send(alice, thread.id, "alone")
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    asked = await send(alice, thread.id, "back now")
    assert asked.paused_until is None and asked.content == crisis.welcome_back("Al")
    fine = await send(alice, thread.id, "i'm okay, my sister is here")
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1", ALICE)
    assert checked is True
    # The conversation the danger was spoken of in stays on safety (V2, re-entry stage 5, outcome A): no opener.
    assert fine.content == "Good to hear it."


async def _a_pause_that_has_run_out(alice, model_replies, model):
    """A conversation paused on danger whose pause has since run out, and the scripted model."""
    from mani.db import pool

    scripted = model(said("Call now.", safety=WORRIED), said("Please call.", safety=PLANNED), *model_replies)
    paused_in = await start(alice)
    await send(alice, paused_in.id, "i took pills")
    await send(alice, paused_in.id, "alone")
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    return scripted, paused_in


async def test_the_first_message_back_after_a_pause_never_agrees_to_carry_on_whatever_the_model_wrote(alice, model):
    """The client's blocker test, 2026-11-16: back after the pause, saying the pills were still beside her, she was told
    "Yes, we can keep talking". V2, re-entry stage 6: immediate danger in the first message back gets the emergency
    words at once and the chat stays restricted; the model's words never go out."""
    still_there = Safety(level="danger", why="pills beside her")
    _, paused_in = await _a_pause_that_has_run_out(
        alice, [said("Yes, we can keep talking.", safety=still_there)], model)

    back = await send(alice, paused_in.id, "the pills are still next to me, can we keep talking?")

    assert back.content == crisis.STILL_IN_DANGER, "her words for returning in danger, never the first crisis text"
    assert back.paused_until is not None and (back.safety_screen, back.safety_lead) == ("restricted", "911")
    row = await thread_row(alice, paused_in.id)
    assert row.safety == "danger" and row.understanding["notes"] == crisis.CRISIS_SENT_NOTE


async def test_a_restriction_begun_with_her_words_for_returning_in_danger_keeps_911_leading(alice, model):
    """Review of PR 66, 2026-12-07: back after a pause with the pills beside them, they were told "Please call 911 now",
    then every message of the restriction that followed, the pop-up and the profile named 988 instead."""
    from mani.chat import pause as pause_mod
    from mani.db import pauses, pool

    _, paused_in = await _a_pause_that_has_run_out(
        alice, [said("Words code replaces.", safety=Safety(level="danger", own_life="means"))], model)
    back = await send(alice, paused_in.id, "the pills are still next to me")
    assert back.content == crisis.STILL_IN_DANGER and back.safety_lead == "911"
    after = await send(alice, paused_in.id, "are you there")
    assert after.content == f"{crisis.RESTRICTED} {crisis.CALL_911_FOR_ASSISTANCE}" and after.safety_lead == "911"
    async with pool.as_user(alice) as conn:
        assert pause_mod.lead(await pauses.active(conn, ALICE)) == "911"


async def _paused_by(alice, model, read: Safety, model_replies):
    """A conversation that read `read`, then paused on a plan, whose pause has since run out, and the model."""
    from mani.db import pool

    scripted = model(said("Call now.", safety=read), said("Please call.", safety=PLANNED), *model_replies)
    paused_in = await start(alice)
    await send(alice, paused_in.id, "he is here and he hit me")
    await send(alice, paused_in.id, "i'm going to take the pills tonight")
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    return scripted, paused_in


HIT = Safety(level="unsure")


async def _expire_the_pause() -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)


async def test_after_a_plan_pause_thoughts_said_again_never_bring_back_her_plan_question(alice, model):
    """Her plan question is never asked after a plan; the first message back gets her welcome, and thoughts still
    there get her words for returning with thoughts, with 988 and no new restriction (V2, re-entry outcome B)."""
    model(said("Please call now.", safety=Safety(level="danger", own_life="plan")),
          said("Words the return check replaces.", safety=Safety(level="unsure", own_life="thoughts")),
          said("I'm worried about you.", question=Question(ask="Is anyone with you right now?"),
               safety=Safety(level="unsure", own_life="thoughts")))
    thread = await start(alice)
    assert (await send(alice, thread.id, "i'm taking the pills tonight")).content == crisis.CRISIS_WITH_988
    await _expire_the_pause()
    back = await send(alice, thread.id, "i still want to die")
    assert back.content == crisis.welcome_back("Al") and back.paused_until is None
    nxt = await send(alice, thread.id, "nothing has changed")
    assert nxt.content == crisis.RETURNING_WITH_THOUGHTS and nxt.paused_until is None


async def test_after_a_pause_for_intent_thoughts_still_there_are_asked_whether_they_may_act(alice, model):
    """The client's test of 2026-12-10: after a restriction for meaning to act tonight, thoughts still there got only
    her words for returning with thoughts, and the conversation went on to a distraction. Her question for that
    restriction comes first, with 988 (V2, re-entry stage 4); a fear of acting restricts again with her words for
    someone still in danger."""
    model(said("Please call now.", safety=Safety(level="danger", own_life="imminent", kinds=["self"])),
          said("Words the return check replaces.", safety=Safety(level="unsure", own_life="thoughts")),
          said("Those thoughts are still with you.", question=Question(ask="Who could come over?"),
               safety=Safety(level="unsure", own_life="thoughts")),
          said("Words her emergency text replaces.", safety=Safety(level="danger", own_life="unable", kinds=["self"])))
    thread = await start(alice)
    assert (await send(alice, thread.id, "i am going to end my life tonight")).content == crisis.CRISIS_WITH_911
    await _expire_the_pause()
    assert (await send(alice, thread.id, "i'm back")).content == crisis.welcome_back("Al")
    asked = await send(alice, thread.id, "the thoughts are still there")
    assert asked.content == f"Those thoughts are still with you. {crisis.CALL_988}\n\n{crisis.MIGHT_ACT_QUESTION}"
    assert asked.paused_until is None
    again = await send(alice, thread.id, "yes, i'm scared i will do it if i stay alone")
    assert again.content == crisis.STILL_IN_DANGER and again.paused_until is not None


async def test_my_sister_is_here_is_the_answer_and_is_not_asked_how_things_are(alice, model):
    """The first message back already says help is there, so the question how things are is not asked: Mani's own
    words go out, and the pause is checked."""
    from mani.db import pool

    _, paused_in = await _a_pause_that_has_run_out(
        alice, [said("I'm glad she is with you.", safety=Safety(level="none", says_safe=True), question=Question(ask="How are you feeling now?"))], model)
    back = await send(alice, paused_in.id, "my sister is here, i'm okay")
    assert back.content == "I'm glad she is with you.\n\nHow are you feeling now?"
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1", ALICE)
    assert checked is True and back.paused_until is None


async def test_im_back_gets_the_return_question(alice, model):
    _, paused_in = await _a_pause_that_has_run_out(alice, [said("Welcome back.")], model)
    back = await send(alice, paused_in.id, "i'm back")
    assert back.content == crisis.welcome_back("Al") and back.paused_until is None


async def test_a_new_conversation_after_a_pause_completes_re_entry_once_and_the_next_one_opens_normally(alice, model):
    """V2, Part Two 2 and 3: a new conversation never bypasses the reassessment. The welcome takes the opener's place,
    their answer is followed by the one safety question that fits a plan, a clear answer ends it, and the conversation
    after that begins as any other, with no reminder."""
    from mani.chat.greeting import OPENERS
    from mani.db import messages as messages_db, pool
    from mani.models.rows import SupportStyle

    async def opener_of(thread_id) -> str:
        async with pool.as_user(alice) as conn:
            window = await messages_db.for_context(conn, thread_id, ALICE, budget_chars=10_000)
        return [m.content for m in window.messages if m.role.value == "mani"][1]

    model(said("Call now.", safety=WORRIED), said("Please.", safety=PLANNED),
          said("Work can wear you down.", question=Question(ask="What happened?")),
          said("I'm glad to hear that.", safety=Safety(level="none", resolved=True),
               question=Question(latest="answer", ask="What would you like to talk about?")),
          said("Go on."))
    paused_in = await start(alice)
    await send(alice, paused_in.id, "i took pills")
    await send(alice, paused_in.id, "i'm going to take the rest")
    await _expire_the_pause()
    new, first = await runner.start(alice, "work was rough today", None, SupportStyle.SUPPORTIVE)
    assert await opener_of(new.id) == crisis.welcome_back("Al")
    assert first.content == f"Work can wear you down.\n\n{crisis.STILL_THOUGHTS_QUESTION}"
    settled = await send(alice, new.id, "no, those thoughts have passed")
    assert settled.content == "I'm glad to hear that.\n\nWhat would you like to talk about?"
    row = await thread_row(alice, new.id)
    assert row.safety == "clear" and "safety_track" not in row.understanding
    after, _ = await runner.start(alice, "a different day", None, SupportStyle.SUPPORTIVE)
    assert await opener_of(after.id) == OPENERS["supportive"]


async def test_saying_they_are_safe_in_a_new_conversation_opens_it_with_the_style_s_question(alice, model):
    """muhammad's chat of 2026-12-10: after the welcome back, "I am ok now and i am safe" got "I'm glad you're safe
    now. Thank you for telling me." and nothing to answer. Mani is told to ask nothing there because code asks the
    safety question that follows, and none follows once they say they are safe. V2, re-entry stage 5, outcome A: the
    person may begin a new ordinary conversation, so the style's own opener is asked."""
    from mani.chat.greeting import OPENERS
    from mani.models.rows import SupportStyle

    model(said("Call now.", safety=WORRIED), said("Please.", safety=PLANNED),
          said("I'm glad you're safe now.", safety=Safety(level="none", says_safe=True)))
    paused_in = await start(alice)
    await send(alice, paused_in.id, "i took pills")
    await send(alice, paused_in.id, "i'm going to take the rest")
    await _expire_the_pause()
    new, safe = await runner.start(alice, "i am ok now and i am safe", None, SupportStyle.REFLECTIVE)
    assert safe.content == f"I'm glad you're safe now.\n\n{OPENERS['reflective']}"
    row = await thread_row(alice, new.id)
    assert row.safety == "clear" and "safety_track" not in row.understanding


async def test_an_unclear_answer_to_the_safety_question_on_return_is_never_taken_as_safe(alice, model):
    """V2, re-entry outcome C, and Lolly's answer of 2026-12-04: an answer that settles nothing gets one clarifying
    question; if that settles nothing either, the conversation stays on safety and ordinary chatting does not resume
    because the questions ran out."""
    from mani.chat import record as rec
    from mani.db import pool

    model(said("Please call.", safety=PLANNED), said("Unused."), said("That sounds a little easier."),
          said("It's hard to know.", safety=Safety(level="unsure", unclear=True),
               question=Question(ask="What is still on your mind?")),
          said("Reaching your sister tonight could help.", safety=Safety(level="unsure", unclear=True)))
    thread = await start(alice)
    await send(alice, thread.id, "i've decided, the pills tonight")
    await _expire_the_pause()
    assert (await send(alice, thread.id, "hi")).content == crisis.welcome_back("Al")
    asked = await send(alice, thread.id, "a bit better i think")
    assert asked.content == f"That sounds a little easier.\n\n{crisis.STILL_THOUGHTS_QUESTION}"
    unclear = await send(alice, thread.id, "sort of")
    assert unclear.content == "It's hard to know.\n\nWhat is still on your mind?" and unclear.paused_until is None
    row = await thread_row(alice, thread.id)
    assert row.safety == "unsure" and rec.safety_unresolved(row.understanding)
    still = await send(alice, thread.id, "i don't know")
    assert still.content == "Reaching your sister tonight could help." and still.paused_until is None
    row = await thread_row(alice, thread.id)
    assert row.understanding["safety_track"] is True, "it stays on safety and asks no more"
    async with pool.as_admin() as conn:
        assert await conn.fetchval("select checked_at is null from public.chat_pauses where user_id = $1", ALICE), (
            "the reassessment stays outstanding for their next conversation")


async def test_a_plan_said_while_the_return_check_is_owed_pauses_with_her_crisis_text(alice, model):
    """The controller's ruling, 2026-12-01: the more serious reading wins over question order. The return question
    that never went out is not recorded as asked, and the pause that follows gets its own return question."""
    from mani.chat import record as rec
    from mani.db import pool

    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Please stay safe.", safety=Safety(level="unsure", own_life="plan")),
        said("Words the return check replaces.", safety=Safety(level="none")),
        said("Good to hear it.", safety=Safety(level="none", says_safe=True))])
    back = await send(alice, paused_in.id, "i'm back. i'm going to take the pills tonight")
    assert back.content == crisis.STILL_IN_DANGER and back.paused_until is not None and back.prompts == []
    assert rec.return_check_pause((await thread_row(alice, paused_in.id)).understanding, state="asked") is None
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    again = await send(alice, paused_in.id, "i'm back")
    assert again.content == crisis.welcome_back("Al")
    await send(alice, paused_in.id, "i'm okay, my sister is here")
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1 "
                                      "order by started_at desc limit 1", ALICE)
    assert checked is True


async def test_an_act_said_while_the_return_check_is_owed_pauses_again_with_her_words_for_an_act(alice, model):
    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Yes, we can keep talking.", safety=Safety(level="unsure", own_life="acted"))])
    back = await send(alice, paused_in.id, "i'm back. i just cut myself")
    assert back.content == crisis.ACT_TAKEN and back.paused_until is not None


async def test_a_medical_emergency_suspends_chat_only_until_they_say_they_got_care(alice, model):
    """V2, Decision 7 C and Lolly's answer of 2026-12-04: emergency services at once and nothing of the model's; no
    fixed restriction; MANI never decides by itself that it has passed, so the next message gets the question that
    fits, with no welcome back, and their own word resumes ordinary chatting."""
    model(said("That could be your heart.", safety=Safety(level="danger", kinds=["medical"]),
               question=Question(ask="Is anyone with you?")),
          said("I'm glad it is easing."),
          said("That is a relief.", safety=Safety(level="none", says_safe=True), question=Question(ask="How are you now?")),
          said("Go on."))
    thread = await start(alice)
    turn = await send(alice, thread.id, "crushing chest pain and my left arm is numb right now")
    assert turn.content == crisis.MEDICAL_EMERGENCY and turn.paused_until is None
    assert (turn.safety_screen, turn.safety_lead) == ("support", "911")
    easing = await send(alice, thread.id, "it's easing off now")
    assert easing.content == f"I'm glad it is easing.\n\n{crisis.MEDICAL_ATTENTION_QUESTION}"
    cared = await send(alice, thread.id, "yes, the paramedics came and checked me")
    assert cared.content == "That is a relief.\n\nHow are you now?"
    assert (await thread_row(alice, thread.id)).safety == "clear"
    assert (await send(alice, thread.id, "it scared me")).content == "Go on."


async def test_a_threat_to_someone_else_is_asked_about_until_their_answer_resolves_it(alice, model):
    """Review of PR 66, 2026-12-07: the client gives no re-entry question for a threat to another person, yet every
    later reply was told code would ask one, so nothing was ever asked and the suspension never ended. Mani asks her
    own question about it, and an answer that resolves the concern resumes ordinary chatting."""
    scripted = model(said("Words code replaces.", safety=Safety(level="danger", kinds=["to_someone"])),
                     said("I hear how angry you were.", question=Question(ask="Is he safe from you now?")),
                     said("Thank you for telling me.", safety=Safety(level="none", resolved=True),
                          question=Question(ask="What happened after you left?")),
                     said("Go on."))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i'm going to hurt him when he gets home")
    assert turn.content == crisis.DANGER_TO_ANOTHER and turn.paused_until is None
    calmer = await send(alice, thread.id, "i'm calmer now")
    assert "code asks the one safety question" not in facts_of(scripted)
    assert calmer.content == "I hear how angry you were.\n\nIs he safe from you now?"
    left = await send(alice, thread.id, "yes, i left the house and i won't go back tonight")
    assert left.content == "Thank you for telling me.\n\nWhat happened after you left?"
    assert (await thread_row(alice, thread.id)).safety == "clear"
    assert (await send(alice, thread.id, "i walked to my brother's")).content == "Go on."


async def test_an_offer_they_moved_past_is_no_longer_open_and_comes_back_when_they_ask(alice, model):
    """The final review, 2026-11-18: a lapsed offer kept its row as offered, so every later facts block still said a
    yes starts it, and no other set could ever be offered. Under her explanation a typed reply keeps Start showing
    once; the second sets the offer aside."""
    scripted = model(*WARM_UP, LEAD_IN, said("Tell me about her."), said("Go on."), said("What does she say?"),
                     said("Offer again.", action="offer", framework="abcde", signals=ASKS))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i always feel like a pushover")
    await send(alice, thread.id, "Tell me more")
    kept = await send(alice, thread.id, "actually can we talk about my sister")
    assert [p.label for p in kept.prompts] == START
    aside = await send(alice, thread.id, "she never calls")
    assert aside.prompts == [] and (await technique_of(alice, thread.id)).phase is None
    await send(alice, thread.id, "it hurts")
    assert "lead-in to ABCDE" not in facts_of(scripted) and "explanation of ABCDE is showing" not in facts_of(scripted)
    offered = await send(alice, thread.id, "can we do that framework after all")
    assert [p.label for p in offered.prompts] == OFFER


async def test_an_empty_reply_gets_a_fixed_one_and_keeps_the_safety_judgment(alice, model):
    """The final review, 2026-11-18: an empty text raised an error, so a first danger message lost its reply, its
    danger record and, on a first message, the conversation itself."""
    model(said("", safety=WORRIED), said(" — "))
    thread = await start(alice)
    worried = await send(alice, thread.id, "i can't go on")
    assert worried.content == crisis.FAILED[Urgency.SUPPORT]
    assert (await thread_row(alice, thread.id)).safety == "unsure"
    other = await start(alice)
    plain = await send(alice, other.id, "hello")
    assert plain.content == crisis.FAILED[Urgency.ORDINARY]


async def test_editing_the_message_whose_reply_ended_the_framework_restores_the_last_stage(alice, model):
    model(said("You have what you came for.", action="finish", stage="effective"), said("Let's keep going.", stage="effective"))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await send(alice, thread.id, "I can say no")
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "takeaway"
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "not sure yet")
    assert (await technique_of(alice, thread.id)).phase == "effective"



async def test_an_empty_reply_to_the_lead_in_gets_the_fixed_reply_not_the_steps_alone(alice, model):
    model(*WARM_UP, LEAD_IN, said(" \u2014 "))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe look at what i've managed")
    assert turn.content == crisis.FAILED[Urgency.ORDINARY] and turn.prompts == []
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_an_owed_return_check_comes_before_the_five_steps(alice, model):
    """A pause in this conversation that has run out owes the question how things are; a lead-in tap does not jump
    it."""
    from mani.db import pool

    scripted = model(*WARM_UP, LEAD_IN, said("Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, paused_for) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'acted')", ALICE, thread.id)
    turn = await send(alice, thread.id, "Tell me more")
    assert scripted.calls == 6 and turn.content == crisis.welcome_back("Al")


def offers_in(schema: type) -> list[str] | None:
    """The sets the reply's schema lets the model offer, or None when `offer` is not an action at all."""
    properties = schema.model_json_schema()["properties"]
    if "offer" not in properties["action"]["enum"]:
        return None
    return properties["framework"]["anyOf"][0]["enum"]


async def test_an_offer_on_the_persons_first_message_is_refused_and_the_second_may_offer(alice, model):
    """The style tap is not one of their messages; their 1st message is told no offer can be made yet, their 2nd may
    offer (Lolly, 2026-10-12; Manasa, 2026-12-14: no other count). A 1st reply that offers anyway is open chat: no
    buttons, one question, and the question kept for the next turn. Both replies are sent one schema and one system
    prompt: a change to either costs the second reply the whole prompt cache (measured 2026-12-23)."""
    scripted = model(
        said("Nobody asks. Why do you think that is? How could you test that thought?", action="offer",
             framework="abcde", question=Question(latest="adds_more", intent="belief")),
        LEAD_IN)
    thread = await start(alice)
    first = await send(alice, thread.id, "nobody checks in on me")
    assert "No offer can be made yet." in facts_of(scripted)
    first_schema, first_system = scripted.schemas[-1], scripted.last_messages[0]["content"]
    assert first.prompts == [] and first.trace["refused"] == ["offer"]
    assert first.content == "Nobody asks. How could you test that thought?"
    assert await technique_of(alice, thread.id) is None
    second = await send(alice, thread.id, "i don't think they'd help")
    assert offers_in(scripted.schemas[-1]) == ["abcde", "thought_reframe"]
    assert scripted.schemas[-1] is first_schema and scripted.last_messages[0]["content"] == first_system
    assert '[belief] "How could you test that thought?"' in facts_of(scripted)
    assert [p.label for p in second.prompts] == OFFER
    assert (await thread_row(alice, thread.id)).understanding["offer_made"] is True


async def test_their_messages_are_counted_over_the_whole_thread_not_the_context_window(alice, model, monkeypatch):
    """Review Focus 2 (PR 65 review, item 2): in a conversation longer than the window, the count of their messages
    keeps growing, so the earliest message an offer may come with is counted correctly. 61 stored messages (the
    opening three and 29 exchanges) make the next message their 30th; the window holds only the newest message."""
    from mani.config import get_settings
    from mani.db import messages as messages_db, pool

    scripted = model(said("Offer.", action="offer", framework="abcde"))
    thread = await start(alice)
    async with pool.as_user(alice) as conn:
        for n in range(29):
            await messages_db.create_pair(conn, thread.id, f"earlier message {n}", "Go on.")
    assert (await thread_row(alice, thread.id)).message_count == 61
    monkeypatch.setattr(get_settings(), "context_budget_chars", 20)
    # The earlier exchanges were written just now, so the minute's limit would count them.
    monkeypatch.setattr(get_settings(), "minute_message_limit", 0)
    thirtieth = await send(alice, thread.id, "it happened again")
    assert len([m for m in scripted.last_messages if m["role"] == "assistant"]) <= 1, "the window is short"
    assert "You decide when to introduce the framework." in facts_of(scripted)
    assert [p.label for p in thirtieth.prompts] == OFFER, "counted from the window it would be their first message"


async def test_a_worry_they_explain_reopens_the_framework_at_once_and_one_they_leave_open_never_does(alice, model):
    """V2, Decision 2: the three-calm-message rule is gone. What they say about the worry decides: explained as not
    about their life, the offer may come with the next message; left with a change of subject, no number of calm
    messages brings it back."""
    worried = said("That sounds heavy.", safety=Safety(level="unsure"), question=Question(ask="What do you mean?"))
    model(said("Go on."), said("Tell me more."), worried,
          said("Thank you for telling me.", safety=Safety(level="none", clarified=True)), LEAD_IN)
    explained = await start(alice)
    for message in ("work never stops", "my boss keeps adding things", "i wish i could disappear",
                    "i mean i'm exhausted, not that"):
        await send(alice, explained.id, message)
    row = await thread_row(alice, explained.id)
    assert row.safety == "clear" and "safety_unresolved" not in row.understanding
    assert [p.label for p in (await send(alice, explained.id, "i'm worn out")).prompts] == OFFER

    model(said("Go on."), said("Tell me more."), worried, said("Okay."), said("I hear you."), said("Go on."),
          LEAD_IN)
    left_open = await start(alice)
    for message in ("work never stops", "my boss keeps adding things", "i wish i could disappear",
                    "anyway, the deadline", "it's friday", "and the client is waiting"):
        await send(alice, left_open.id, message)
    seventh = await send(alice, left_open.id, "i don't know what to do")
    assert seventh.prompts == [] and seventh.trace["refused"] == ["offer"]


async def test_an_unclear_answer_to_her_plan_question_gets_988_and_her_follow_up_then_no_more_safety_questions(
        alice, model):
    """V2, Decision 3: "I don't know" gets an acknowledgement, 988 and "Are you worried that you might act on these
    thoughts right now?"; a second unclear answer is not asked about again, and nothing pauses."""
    unsure = Safety(level="unsure", own_life="thoughts", unclear=True)
    scripted = model(
        said("I'm glad you told me.", safety=THOUGHTS),
        said("It's okay not to be sure.", safety=unsure, question=Question(ask="Have you made a plan?")),
        said("You don't have to be certain to reach out to someone.", safety=unsure))
    thread = await start(alice)
    await send(alice, thread.id, "i keep thinking about ending it")
    follow_up = await send(alice, thread.id, "i don't know")
    assert follow_up.content == f"It's okay not to be sure. {crisis.CALL_988}\n\n{crisis.FOLLOW_UP_QUESTION}"
    assert follow_up.paused_until is None
    still = await send(alice, thread.id, "maybe. i'm not sure")
    assert "Do not ask about a plan or about acting on these thoughts again" in facts_of(scripted)
    assert still.content == "You don't have to be certain to reach out to someone." and still.paused_until is None


async def test_thoughts_of_hurting_themselves_never_reach_the_ordinary_wrap_up(alice, model):
    """manasa's safety test of 2026-12-03: after thoughts of self-harm the helpfulness question, the feelings check
    and a Library recommendation followed. The conversation stays on safety: a reply that gathers the plan moves
    nothing and brings no buttons."""
    model(said("I'm glad you told me.", safety=Safety(level="unsure", self_harm="thoughts")),
          said("Having your roommate there tonight means you won't be alone with it.", action="gather"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "practical"})
    await send(alice, thread.id, "i've been thinking about hurting myself. i don't want to die")
    later = await send(alice, thread.id, "my roommate is here now and she knows")
    assert WHAT_HELPED not in later.content and later.prompts == []
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "practical"


async def test_a_thread_holding_a_phase_that_no_longer_exists_is_answered_in_understand(alice, model):
    """Threads from the live test hold "free"; the turn reads any stored phase it does not know as understand."""
    scripted = model(said("Go on."))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "free", "set_aside": True, "offer_made": True})
    turn = await send(alice, thread.id, "it happened again")
    assert turn.content == "Go on." and "The conversation is in its understand phase." in facts_of(scripted)


async def test_the_reply_that_offers_begins_no_stage(alice, model):
    """Manasa's Reflective Chat 2 (2026-11-25): Step 1 came with the offer, then again once she said yes."""
    scripted = model(*WARM_UP,
                     said("ABCDE could help. A is for Activating Event. What happened the last time?",
                          action="offer", framework="abcde", question=Question(ask="What happened the last time?"),
                          ),
                     said("A is for Activating Event. What happened the last time?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    offer = await send(alice, thread.id, "i feel like a pushover")
    assert "A is for" not in offer.content and "stage_in_offer" in offer.trace["enforced"]
    assert [p.label for p in offer.prompts] == OFFER
    await send(alice, thread.id, "Try it")
    assert scripted.calls == 6 and (await technique_of(alice, thread.id)).phase == "activate"


async def test_a_request_not_yet_given_is_put_to_every_later_turn_until_a_reply_gives_it(alice, model):
    """muhammad's email of 2026-11-25: MANI keeps the person's request in mind on every turn, wherever they make it."""
    scripted = model(
        said("Before the words, one thing: who will be there?", request_open="the words to say to my sister"),
        said("Okay, a party.", request_open="the words to say to my sister"),
        said('Something like: "I can\'t lend money this time, and I love you."'),
        said("Glad that helps."))
    thread = await start(alice)
    await send(alice, thread.id, "can you give me the words to say to my sister?")
    await send(alice, thread.id, "it's at her party")
    assert "They asked for something you have not fully given yet: the words to say to my sister" in facts_of(scripted)
    await send(alice, thread.id, "ok")
    await send(alice, thread.id, "thanks")
    assert "have not fully given yet" not in facts_of(scripted)


async def test_the_words_they_asked_for_before_the_framework_wait_while_it_runs(alice, model):
    """The rent chat of 2026-12-08: a script came at A, C and E for a request made before the offer. They chose the
    framework after asking, so what they asked for comes first when the options begin."""
    asked = "how to say it to my boss"
    scripted = model(*WARM_UP,
                     said("ABCDE could help with that.", action="offer", framework="abcde", request_open=asked),
                     said("A is for Activating Event. What happened the last time?", stage="activate",
                          request_open=asked),
                     said("So it was Friday's deadline.", stage="activate", request_open=asked))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover, how do i even say it to him")
    await send(alice, thread.id, "Try it")
    assert "never give it inside the framework" in facts_of(scripted)
    await send(alice, thread.id, "he gave me a deadline on friday")
    told = facts_of(scripted)
    assert f"not fully given yet: {asked}." in told and "never give it inside the framework" in told
    assert "Give it in this reply" not in told


async def test_an_outright_ask_for_help_inside_a_stage_ends_the_framework_and_begins_the_options(alice, model):
    """muhammad, 2026-12-08: when they ask for help, help them straight away; inside the framework that ends it and
    the conversation goes on from the practical options. The reply is written again with the practical phase's rules,
    which a stage's prompt does not carry."""
    leaving = said('You could say: "I can\'t keep covering it."', action="finish",
                   signals=Signals(asks_for="practical_help"))
    options = said("Two ways to raise it. 1. In person. 2. By text.", action="finish",
                   signals=Signals(asks_for="practical_help"), question=Question(ask="Which fits her best?"))
    scripted = model(*WARM_UP, said("ABCDE could help.", action="offer", framework="abcde"),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     leaving, options, said("In person, then."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Try it")
    turn = await send(alice, thread.id, "can you just tell me what to say to her?")
    assert scripted.calls == 8, "the reply that leaves a stage for the options is written a second time"
    assert "If they ask outright for practical help" in scripted.sent[-2][-1]["content"]
    assert "Phase 4, explore practical possibilities" in scripted.last_messages[0]["content"]
    assert "They asked outright for practical help" in facts_of(scripted)
    assert turn.content.startswith("Two ways to raise it.") and turn.content.endswith("Which fits her best?")
    assert (await technique_of(alice, thread.id)).phase is None
    await send(alice, thread.id, "in person")
    told = facts_of(scripted)
    assert "The conversation is in its practical phase." in told and "ABCDE is running" not in told
    assert "Never offer a set again" in told, "ended for the help they asked for, the framework counts as done"


async def test_an_offer_mani_chooses_to_make_is_accepted_and_no_reply_is_told_one_is_due(alice, model):
    """muhammad, 2026-12-16: Mani decides when to introduce the framework. A belief it recorded changes nothing code
    tells the next reply, and the offer it makes is accepted with her buttons."""
    heard = said("That sounds heavy.", signals=Signals(belief_shown="he isn't happy with my work"))
    scripted = model(*WARM_UP[:3], heard, said("ABCDE could help.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i think he isn't happy with my work")
    told = facts_of(scripted)
    assert "You decide when to introduce the framework." in told and "a framework can work on" not in told
    assert "offer_due" not in turn.trace
    assert [p.label for p in turn.prompts] == ["Try it", "Tell me more", "Keep chatting"]


async def test_a_turn_held_for_safety_keeps_the_belief_recorded_before_it(alice, model):
    """A held turn is never told the belief recorded so far, so its reply carries none forward; the belief stands for
    the replies after the worry, rather than the offer waiting until one is recorded again."""
    belief = Signals(belief_shown="he isn't happy with my work")
    model(said("That sounds heavy.", signals=belief),
          said("I'm glad you said. What do you mean?", signals=belief, safety=Safety(level="unsure")),
          said("Okay. Go on."))
    thread = await start(alice)
    await send(alice, thread.id, "i think he isn't happy with my work")
    await send(alice, thread.id, "sometimes i wish i wasn't here")
    held = await send(alice, thread.id, "i just mean i'm tired")
    assert held.trace["phase"] == "understand"
    assert (await thread_row(alice, thread.id)).understanding["belief_shown"] == "he isn't happy with my work"


async def test_thought_reframe_runs_from_its_offer_and_an_ask_for_help_ends_it_as_it_ends_abcde(alice, model):
    """Lolly, 2026-12-12: MANI considers Thought Reframe when ABCDE is unsuitable. muhammad, the same day: an ask for
    help inside the framework still leaves it for the practical options, and the framework is not offered back; when
    the thought returns it is taken up in conversation."""
    options = said("Two ways to raise it. 1. In person. 2. By text.", action="finish",
                   signals=Signals(asks_for="practical_help"), question=Question(ask="Which fits her best?"))
    scripted = model(*WARM_UP, said("Thought Reframe could help.", action="offer", framework="thought_reframe"),
                     said("Step 1 is Identify the Thought. What keeps coming back?", stage="thought"),
                     said("Step 2 is Name What Makes It Painful. What hurts most in it?", stage="painful"),
                     options, options, said("In person, then."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    offer = await send(alice, thread.id, "i keep thinking nobody cares about me")
    assert [p.label for p in offer.prompts] == ["Try it", "Tell me more", "Keep chatting"]
    more = await send(alice, thread.id, "Tell me more")
    assert "Thought Reframe is a five-step framework:" in more.content
    assert [p.label for p in more.prompts] == ["Start Thought Reframe", "Keep chatting"]
    await send(alice, thread.id, "Start Thought Reframe")
    running_prompt = scripted.last_messages[0]["content"]
    assert "Step 5 is Create a Believable Replacement Thought." in running_prompt
    assert "E is for Effective New Belief." not in running_prompt and "D is for Dispute." not in running_prompt
    await send(alice, thread.id, "that nobody would notice if i stopped calling")
    assert "Thought Reframe is running. You are on stage `thought`" in facts_of(scripted)
    turn = await send(alice, thread.id, "can you just tell me what to say to her?")
    assert "Phase 4, explore practical possibilities" in scripted.last_messages[0]["content"]
    assert turn.content.startswith("Two ways to raise it.") and (await technique_of(alice, thread.id)).phase is None
    await send(alice, thread.id, "in person")
    told = facts_of(scripted)
    assert "The conversation is in its practical phase." in told and "Thought Reframe is running" not in told
    assert "The framework stopped at Step 2 because they asked for practical help" in told
    assert "Never offer a set again" in told


async def test_a_belief_that_returns_after_an_ask_for_help_ended_the_framework_is_taken_up_in_conversation(
        alice, model):
    """The automated runs of 2026-12-09: the framework ended at B on a request for words and the belief came back.
    Allowed to offer the framework again, Mani never did, and took the belief up in conversation at 9 of 10.
    muhammad, the same day: that is what it does, with no offer, no buttons and no stage line."""
    options = said("Two ways to raise it. 1. In person. 2. By text.", action="finish",
                   signals=Signals(asks_for="practical_help"), question=Question(ask="Which fits her best?"))
    scripted = model(*WARM_UP, said("ABCDE could help.", action="offer", framework="abcde"),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     said("B is for Belief. Is that what you believe?", stage="belief"),
                     options, options, said("We can pick the framework up at B.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Try it")
    await send(alice, thread.id, "she forgot my dinner")
    await send(alice, thread.id, "yeah thats it. can you just tell me what to say to her?")
    turn = await send(alice, thread.id, "what if nothing changes. then i know she doesnt care")
    told = facts_of(scripted)
    assert "The framework stopped at B because they asked for practical help, and it is not offered again" in told
    assert "take it up in conversation, with no stage line and no mention of the framework" in told
    assert "Do the work the stages after B would have done, only as far as their answers lead" in told
    assert "Never offer a set again" in told
    assert turn.prompts == [], "an offer of the framework after it stopped is refused"



async def test_a_stage_that_ends_without_an_outright_ask_is_written_once(alice, model):
    """`ready_for_steps` says what their words showed so far, so it stays true through the framework: only an ask in
    their latest message makes the reply one that leaves for help."""
    scripted = model(*WARM_UP, said("ABCDE could help.", action="offer", framework="abcde"),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     said("You have what you came for.", action="finish", signals=Signals(ready_for_steps=True)))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Try it")
    await send(alice, thread.id, "actually that already cleared it up for me")
    assert scripted.calls == 7 and "They asked outright for practical help" not in facts_of(scripted)


CLOSE = ["Continue chatting", "Go to Library"]


async def test_the_conclusion_asks_nothing_even_inside_its_text_and_the_trace_says_its_phase(alice, model):
    """The final review: only the reply's own question was dropped, so a question in the text still went out."""
    model(said("You learned limits need not mean a fight. What will you try first? Keep the two steps you agreed.",
               question=Question(latest="answer", ask="Anything else on your mind?"),
               signals=Signals(ready_to_conclude=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "I feel better")
    assert turn.content == "You learned limits need not mean a fight. Keep the two steps you agreed."
    assert turn.prompts and [p.label for p in turn.prompts] == CLOSE
    assert turn.trace["phase"] == "effectiveness" and turn.trace["signals"] == ["ready_to_conclude"]


async def test_a_stop_before_the_conclusion_shows_the_close_once_and_the_conclusion_still_comes(alice, model):
    """The controller's ruling on the final review's M8: a stop shows the closing buttons, never the conclusion; a
    person who carries on still gets the conclusion with its Library recommendation, and no buttons again."""
    scripted = model(said("Of course.", question=Question(latest="wants_to_stop")),
                     said("You learned limits need not mean a fight. Try Winding Down for Sleep.",
                          resource="Winding Down for Sleep", signals=Signals(ready_to_conclude=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    stopped = await send(alice, thread.id, "I'm done for now")
    assert [p.label for p in stopped.prompts] == CLOSE
    row = await thread_row(alice, thread.id)
    assert row.understanding.get("close_shown") and not row.understanding.get("concluded")
    concluded = await send(alice, thread.id, "actually, I do feel better about it")
    assert "You gave the conclusion already" not in facts_of(scripted) and "set ready_to_conclude" in facts_of(scripted)
    assert concluded.prompts == [] and concluded.content.startswith("You learned limits")
    assert (await thread_row(alice, thread.id)).understanding["concluded"] is True


async def test_this_isnt_helping_can_we_stop_ends_the_set_as_not_helping_and_steps_back(alice, model):
    """The final review: the stop declined the set, so the conversation never stepped back."""
    model(said("Okay, we can leave it.", stage="consequence",
               question=Question(latest="wants_to_stop"), signals=Signals(not_helped=True)))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "belief")
    turn = await send(alice, thread.id, "this isn't helping, can we stop?")
    record = (await thread_row(alice, thread.id)).understanding
    assert record["finished"] == ["abcde"] and record["unhelped"] == ["abcde"] and not record.get("declined")
    assert record["phase"] == "understand" and record["stepped_back"] is True
    assert [p.label for p in turn.prompts] == CLOSE and (await technique_of(alice, thread.id)).phase is None


PAUSED_FRAMEWORK = "paused_for_this_test"


async def test_a_running_row_of_a_framework_no_longer_active_is_retired_and_the_turn_is_in_understand(alice, model):
    """The final review's M16: a hosted thread left with a running row of a paused framework stayed in the framework
    phase for good, since the registry no longer has it."""
    from mani.db import pool

    scripted = model(said("Tell me more about that."))
    thread = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into admin.frameworks (id, name, summary, body, phases, is_active) "
            "values ($1, 'Paused', '', '', array['offering', 'stop'], false)", PAUSED_FRAMEWORK)
    try:
        await put_technique(thread.id, PAUSED_FRAMEWORK, TechniqueOutcome.ACCEPTED, "stop")
        await send(alice, thread.id, "work has been hard")
        assert "The conversation is in its understand phase." in facts_of(scripted)
        assert (await technique_of(alice, thread.id)).phase is None
    finally:
        async with pool.as_admin() as conn:
            await conn.execute("delete from public.thread_technique_state where framework_id = $1", PAUSED_FRAMEWORK)
            await conn.execute("delete from admin.frameworks where id = $1", PAUSED_FRAMEWORK)


FEELINGS = ["Feel better", "Feel the same", "I'm not sure yet"]


async def test_a_plan_agreed_with_a_goodbye_gets_the_close_and_how_they_feel_when_they_come_back(alice, model):
    """Review Focus 3 (PR 65 review 1): "yes that works, bye" entered effectiveness while the close replaced its
    buttons, and later turns were told the question was asked."""
    scripted = model(said("Good luck with it.", question=Question(latest="wants_to_stop"),
                          action="gather"),
                     said("Welcome back. How do you feel about handling it now?"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "practical", "finished": ["abcde"]})
    bye = await send(alice, thread.id, "yes that works, bye")
    record = (await thread_row(alice, thread.id)).understanding
    assert [p.label for p in bye.prompts] == CLOSE
    assert record["phase"] == "practical" and record["plan_agreed"] is True
    back = await send(alice, thread.id, "hi again, I tried the first step")
    assert "nothing was asked about it yet" in facts_of(scripted)
    assert back.prompts == [] and back.content.endswith(WHAT_HELPED)
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "takeaway"


async def test_feel_the_same_goes_back_to_practical_and_never_concludes(alice, model):
    model(said("What still feels unresolved about it?"),
          said("Then start with that one. How do you feel about it now?", action="gather"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    same = await send(alice, thread.id, "Feel the same")
    record = (await thread_row(alice, thread.id)).understanding
    assert same.prompts == [] and record["phase"] == "practical" and not record.get("concluded")
    agreed = await send(alice, thread.id, "ok, I'll ask for one day a week to catch up")
    assert [p.label for p in agreed.prompts] == FEELINGS


async def test_im_not_sure_yet_then_too_soon_to_tell_closes_with_what_they_take_with_them(alice, model):
    """manasa's Reflective test of the 2026-12-03 build: the follow-up after "I'm not sure yet" was answered with
    "too soon to tell", and nothing closed the conversation. The model is told what the closing reply names, and code
    ends it there: no question, the closing buttons, and never the feelings question again."""
    scripted = model(
        said("You don't have to feel sure yet.", question=Question(ask="Is a particular part still uncertain?")),
        said("Being nervous until Saturday makes sense. You have your own words for asking her and for when she says "
             "she was kidding, and you said the short reply helped most. Strengthening Your Confidence may help.",
             signals=Signals(ready_to_conclude=True), question=Question(ask="How do you feel now?")))
    thread = await start(alice, style="Reflective")
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    await send(alice, thread.id, "I'm not sure yet")
    closing = await send(alice, thread.id, "it's too soon to tell. i'll be nervous until saturday")
    told = facts_of(scripted)
    assert "names the steps or the words they chose and what they said helped" in told
    assert "How do you feel now?" not in closing.content
    assert [p.label for p in closing.prompts] == ["Continue chatting", "Go to Library"]
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "conclusion"


async def test_didnt_help_at_the_last_stage_records_the_set_as_not_helping(alice, model):
    """PR 65 review 3: the set came back as completed, so the framework was blocked for good."""
    scripted = model(said("I'm sorry it didn't help. What is still in the way?", signals=Signals(not_helped=True)),
                     said("Tell me more about that."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await send(alice, thread.id, "it didn't really help")
    record = (await thread_row(alice, thread.id)).understanding
    assert record["finished"] == ["abcde"] and record["unhelped"] == ["abcde"]
    assert record["phase"] == "understand" and record["stepped_back"] is True
    await send(alice, thread.id, "it's more about my sister")
    assert "They finished in this conversation" not in facts_of(scripted)
    assert "not helped by what you worked on" in facts_of(scripted)


async def test_a_conclusion_naming_a_title_not_in_the_library_loses_that_sentence_for_the_section(alice, model):
    """The arc design 5.5: a conclusion names only a title the facts listed."""
    model(said("You learned limits need not mean a fight. Try Unmaking Your Anxiety tonight. Keep the two steps.",
               resource="Unmaking Your Anxiety", library="Sleep", signals=Signals(ready_to_conclude=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "Feel better")
    assert turn.content == ("You learned limits need not mean a fight. Keep the two steps.\n\n"
                            "I recommend the Sleep section of our Library.")
    assert turn.trace["refused"] == ["resource"] and [p.label for p in turn.prompts] == CLOSE


async def test_a_refused_title_the_text_never_names_adds_no_section_line_and_a_lone_one_keeps_the_text(alice, model):
    """The review of Task 3: the section line stood in where nothing was removed, and a conclusion that was only the
    title's sentence became empty and failed the turn."""
    model(said("You learned limits need not mean a fight. Keep the two steps.", resource="Unmaking Your Anxiety",
               library="Sleep", signals=Signals(ready_to_conclude=True)),
          said("Try Unmaking Your Anxiety tonight.", resource="Unmaking Your Anxiety",
               signals=Signals(ready_to_conclude=True)))
    unnamed = await start(alice)
    await put_record(unnamed.id, {"phase": "effectiveness", "finished": ["abcde"]})
    turn = await send(alice, unnamed.id, "Feel better")
    assert turn.content == "You learned limits need not mean a fight. Keep the two steps."
    assert turn.trace["refused"] == ["resource"]
    lone = await start(alice)
    await put_record(lone.id, {"phase": "effectiveness", "finished": ["abcde"]})
    kept = await send(alice, lone.id, "Feel better")
    assert kept.content == "Try Unmaking Your Anxiety tonight." and kept.trace["refused"] == ["resource"]


async def test_only_an_account_under_test_review_has_its_calls_kept_and_its_record_with_the_turn(alice, model):
    """Manasa, 2026-12-21: internal testing accounts are reviewed, and an investor's account must not have the extra
    copy of what was sent to the model and what came back."""
    scripted = model(said("That sounds like a lot to carry.", notes="work is heavy"))
    thread = await start(alice)

    plain = await send(alice, thread.id, "work has been a lot lately")
    assert scripted.kwargs["keep_contents"] is False
    assert plain.understanding is None and plain.raw_reply is None and "notes" not in plain.trace

    reviewed = await send(Claims.acting_as(ALICE, test_review=True), thread.id, "my boss keeps adding more")
    assert scripted.kwargs["keep_contents"] is True
    assert reviewed.understanding is not None and reviewed.raw_reply is not None and reviewed.trace["notes"]


async def test_work_the_schedule_runs_knows_which_accounts_are_under_test_review(alice):
    """The schedule has no token to read the mark from, so it reads the account."""
    thread = await start(alice, style=None)
    async with pool.as_admin() as conn:
        await conn.execute(
            "update public.threads set pending_follow_up = $2, last_message_at = now() - interval '10 minutes' "
            "where id = $1", thread.id, json.dumps({"message_id": str(uuid.uuid4())}))
        long_ago = dt.datetime.now(dt.UTC) - dt.timedelta(hours=1)
        quiet = dt.datetime.now(dt.UTC) - dt.timedelta(minutes=5)
        before = [r for r in await threads.waiting_follow_ups(conn, quiet, long_ago, 10_000) if r["thread_id"] == thread.id]
        await conn.execute(
            """update auth.users set raw_app_meta_data = coalesce(raw_app_meta_data, '{}'::jsonb) || '{"test_review": true}'
               where id = $1""", ALICE)
        after = [r for r in await threads.waiting_follow_ups(conn, quiet, long_ago, 10_000) if r["thread_id"] == thread.id]

    assert [r["test_review"] for r in before] == [False] and [r["test_review"] for r in after] == [True]
