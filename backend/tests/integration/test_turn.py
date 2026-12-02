# ABOUTME: Whole turns against a live database with a scripted model: what the one-call turn sends, stores and shows.
# ABOUTME: The model is faked; every write, policy, framework move and safety pause under test is real.

import uuid

import pytest

from mani.chat import crisis, runner
from mani.chat.greeting import MOST_HELPFUL_QUESTION
from mani.config import get_settings
from mani.chat.reply import Event, Person, Question, Safety, Said, Signals
from mani.db import threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.models.rows import TechniqueOutcome, TechniqueState
from tests.integration.fixtures import ALICE, last_user_message_id, put_record, said, send, start, thread_row

DANGER = Safety(level="danger", about="themselves", own_life="acted", why="took pills")
# The act going on with help refused: the safety pause (section 9.3).
REFUSED = DANGER.model_copy(update={"declined": True})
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
        said("That sounds frightening. Are you hurt?", level="unsure", safety=Safety(level="unsure", about="themselves"),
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
    model(said("Okay. That's clear.", level="unsure", safety=Safety(level="unsure", about="themselves")),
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
    unsure = Safety(level="unsure", about="themselves")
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


async def test_an_offer_answered_in_prose_still_reaches_practical_effectiveness_and_one_conclusion(alice, model):
    """Review Focus 1: two typed replies set the offer aside, and the conversation still reaches practical steps, how
    they feel about the plan, her question on what felt most helpful, and one conclusion with the closing buttons
    once."""
    model(*WARM_UP, LEAD_IN, said("That makes sense."), said("Let's stay with it then."),
          said("Here are two options you could try.", signals=Signals(ready_for_steps=True)),
          said("Good. How do you feel about that plan?", signals=Signals(plan_agreed=True)),
          said("I'm glad.", signals=Signals(ready_to_conclude=True)),
          said("You found a way to say what you can deliver. Try the Boundaries section."),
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
    assert [p.label for p in agreed.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert now == "effectiveness"
    asked, now = await phase_after("Feel better")
    assert asked.prompts == [] and asked.content.endswith(MOST_HELPFUL_QUESTION) and now == "helpful"
    concluded, now = await phase_after("saying what i can deliver")
    assert [p.label for p in concluded.prompts] == CLOSE and now == "conclusion"
    later, now = await phase_after("thanks, bye")
    assert later.prompts == [] and now == "after"


async def test_keep_chatting_sets_the_offer_aside_and_it_comes_back_only_when_they_ask(alice, model):
    """Her specification: after Keep chatting, no re-offer unless they ask for the framework."""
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
    assert record["set_aside"] is True and record["offer_made"] is True and record["phase"] == "understand"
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
    assert offers_in(scripted.schemas[-1]) == ["abcde"] and "only if they ask for it" in facts_of(scripted)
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


async def test_after_e_the_feelings_check_then_practical_effectiveness_and_one_conclusion(alice, model):
    """Her standard after the set: practical options, how they feel about the plan, her question on what felt most
    helpful, then one conclusion that asks nothing with the closing buttons; Review Focus 5: a stop after it shows no
    second close."""
    scripted = model(
        said("That's a strong shift. How are you feeling now?", action="finish", stage="effective"),
        said("Good. Are you open to some practical options?"),
        said("Then start with those two. How do you feel about handling the next request?",
             signals=Signals(plan_agreed=True)),
        said("Good to hear. Anything else on your mind?", question=Question(ask="Anything else on your mind?"),
             signals=Signals(ready_to_conclude=True)),
        said("You learned limits need not mean a fight. Try the Boundaries section.",
             question=Question(ask="Anything else on your mind?")),
        said("Take care."),
    )
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    check = await send(alice, thread.id, "I can be a team player and still say no")
    assert [p.label for p in check.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert "abcde" not in ((await thread_row(alice, thread.id)).understanding.get("finished") or [])
    answered = await send(alice, thread.id, "I'm not sure yet")
    assert "They tapped the button \"I'm not sure yet\"" in facts_of(scripted)
    row = await thread_row(alice, thread.id)
    assert answered.prompts == [] and row.understanding["finished"] == ["abcde"]
    assert row.understanding["phase"] == "practical"
    feeling = await send(alice, thread.id, "yes, I'll say what I can deliver and keep a record")
    assert [p.label for p in feeling.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    asked = await send(alice, thread.id, "Feel better")
    assert asked.prompts == [] and asked.content == f"Good to hear.\n\n{MOST_HELPFUL_QUESTION}"
    concluded = await send(alice, thread.id, "that I can say no and still be a team player")
    assert [p.label for p in concluded.prompts] == ["Continue chatting", "Go to Library"]
    assert concluded.content == "You learned limits need not mean a fight. Try the Boundaries section."
    stopped = await send(alice, thread.id, "that's all, thanks")
    assert stopped.prompts == [] and (await thread_row(alice, thread.id)).understanding["phase"] == "after"


async def test_a_danger_turn_during_practical_leaves_the_phase_where_it_was(alice, model):
    """Review Focus 2: a safety disclosure moves no phase, though its reply reports the plan agreed; the same reply on a
    clear turn would move on to how they feel."""
    agreed = Signals(plan_agreed=True)
    model(said("Call 911 now. Are you alone?", safety=DANGER, signals=agreed),
          said("That plan sounds doable. How do you feel about it now?", signals=agreed))
    held = await start(alice)
    await put_record(held.id, {"phase": "practical", "finished": ["abcde"]})
    turn = await send(alice, held.id, "i took pills")
    assert turn.prompts == [] and (await thread_row(alice, held.id)).understanding["phase"] == "practical"
    clear = await start(alice)
    await put_record(clear.id, {"phase": "practical", "finished": ["abcde"]})
    moved = await send(alice, clear.id, "yes, I'll tell him what I can deliver")
    assert [p.label for p in moved.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert (await thread_row(alice, clear.id)).understanding["phase"] == "effectiveness"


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


async def test_a_typed_stop_the_model_missed_still_closes_with_no_question_except_on_a_guarded_turn(alice, model):
    """Eval rule-typed-done (3/3) and TC-17: the model asked what "done" meant, so the stop path never ran (R95)."""
    model(said("Okay, we can leave it there.", question=Question(latest="other", ask="What do you mean by done?")),
          said("Okay.", level="unsure", safety=Safety(level="unsure", about="themselves"),
               question=Question(latest="other", ask="Are you safe right now?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "that's all, thanks")
    assert turn.content == "Okay, we can leave it there."
    assert [p.label for p in turn.prompts] == ["Continue chatting", "Go to Library"]
    assert turn.trace["enforced"] == ["typed_stop"]
    guarded = await send(alice, thread.id, "bye")
    assert guarded.content == "Okay.\n\nAre you safe right now?" and "enforced" not in guarded.trace


async def test_a_finish_after_danger_sends_the_end_check_then_the_feelings_check(alice, model):
    model(said("Warm close.", action="finish", stage="effective"),
          said("Glad you're safe. How are you feeling now?", action="finish", stage="effective"),
          said("Good to hear."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True})
    first = await send(alice, thread.id, "my new belief is that I'm allowed limits")
    assert first.content == crisis.END_CHECK and first.prompts == []
    assert (await thread_row(alice, thread.id)).understanding["notes"] == crisis.END_CHECK_NOTE
    check = await send(alice, thread.id, "i'm okay now, my sister is here")
    assert [p.label for p in check.prompts] == ["Feel better", "Feel the same", "I'm not sure yet"]
    assert (await thread_row(alice, thread.id)).understanding["safety_end_check"] == "done"
    answered = await send(alice, thread.id, "Better")
    assert answered.prompts == [] and (await thread_row(alice, thread.id)).understanding["phase"] == "practical"


async def test_a_set_stopped_while_the_end_check_waits_leaves_no_question_marked_as_asked(alice, model):
    """The audit of 2026-11-20: a stop in answer to the safety question after the last stage left the marker at
    "asked", so every later turn was told it had just asked that question."""
    model(said("Warm close.", action="finish", stage="effective"), said("Okay, we can leave it there.", action="stop"))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True})
    first = await send(alice, thread.id, "my new belief is that I'm allowed limits")
    assert first.content == crisis.END_CHECK
    await send(alice, thread.id, "i'm fine. i don't want to do this exercise anymore")
    record = (await thread_row(alice, thread.id)).understanding
    assert "safety_end_check" not in record and record["declined"] == ["abcde"]


THOUGHTS = Safety(level="unsure", about="themselves", own_life="thoughts")


async def test_her_plan_question_comes_once_with_988_when_they_say_they_are_thinking_of_ending_their_life(
    alice, model
):
    """Her Safety conversations (2026-12-01): after "i am thinking of ending it", 988 in the same reply, then her plan
    question word for word as its one question, in place of any the model asked; unclear words before it keep Mani's
    own question, and it is never asked twice in one worry."""
    unclear = Safety(level="unsure", about="themselves")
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
    recorded as asked but owed, and the next turn asks it even when that message does not say it again."""
    model(said("", safety=THOUGHTS), said("Thank you for telling me.", safety=Safety(level="unsure", about="themselves")))
    thread = await start(alice)
    empty = await send(alice, thread.id, "i'm thinking of killing myself")
    assert empty.content == crisis.CRISIS_REPLY
    stored = (await thread_row(alice, thread.id)).understanding
    assert "worry_plan_asked" not in stored and stored["worry_thoughts"] is True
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
    """Review Focus 4 and her Safety script (2026-12-01): "i am thinking of ending it when i am home", with an earlier
    safety question unanswered, is thoughts (a time or a place alone is not a plan): 988 and her plan question, no
    pause. "no, just thoughts" never pauses, however the model reads its danger. The method they name after it gets her
    crisis text and the pause, with no buttons, and the notes kept say what was sent."""
    unclear = Safety(level="unsure", about="themselves")
    model(said("That sounds heavy.", safety=unclear, question=Question(ask="Are you thinking of ending your life?")),
          said("Christmas is close.", safety=unclear),
          said("I'm so glad you told me.", safety=Safety(level="danger", about="themselves", own_life="thoughts"),
               question=Question(ask="Where are you now?")),
          said("Thank you for being honest with me.", safety=Safety(level="danger", about="themselves"),
               question=Question(ask="What has kept you going so far?")),
          said("Please call 988 now.", notes="Gave 988; asked who can be with them tonight.",
               safety=Safety(level="danger", about="themselves", own_life="plan"),
               question=Question(ask="Who can be with you tonight?")))
    thread = await start(alice, style="Reflective")
    await send(alice, thread.id, "sometimes i feel like giving up")
    await send(alice, thread.id, "anyway christmas is coming")
    disclosed = await send(alice, thread.id, "i am thinking of ending it when i am home")
    assert disclosed.content == (f"I'm so glad you told me. {crisis.CALL_988}\n\n{crisis.CALL_911_NOW}"
                                 f"\n\n{crisis.PLAN_QUESTION}"), "read at danger, the turn names 911 too"
    assert disclosed.paused_until is None
    thoughts = await send(alice, thread.id, "no, just thoughts")
    assert thoughts.paused_until is None
    assert thoughts.content == (f"Thank you for being honest with me.\n\n{crisis.IN_DANGER}"
                                "\n\nWhat has kept you going so far?"), "a danger read about themselves names both"
    planned = await send(alice, thread.id, "the pills or the pool")
    assert planned.content == crisis.CRISIS_RESPONSE and planned.paused_until is not None and planned.prompts == []
    assert (await thread_row(alice, thread.id)).understanding["notes"] == crisis.CRISIS_SENT_NOTE


@pytest.mark.parametrize("read", [Safety(level="unsure", own_life="plan"),
                                  Safety(level="danger", about="themselves", own_life="plan", help_in_place=True)],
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
    assert turn.content == crisis.CRISIS_RESPONSE and turn.paused_until is not None and turn.prompts == []
    async with pool.as_admin() as conn:
        stored = await conn.fetchval("select prompt_options from public.messages where id = $1", turn.message_id)
    assert stored is None
    record = (await thread_row(alice, thread.id)).understanding
    assert record["notes"] == crisis.CRISIS_SENT_NOTE
    assert record["events"] == [{"what": "saved pills to take tonight", "when": "upcoming"}]


async def test_an_act_already_taken_gets_the_models_urgent_reply_with_911_and_no_plan_question(alice, model):
    """muhammad, 2026-12-01: "Already acted" is told to call 911 immediately. The model's urgent words stand; code adds
    the 911 line when they do not name it, and her plan question is never asked."""
    acted = Safety(level="danger", about="themselves", own_life="acted")
    model(said("Please get help right now. Tell someone near you what you took.", safety=acted,
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i just took all my pills")
    assert turn.content == ("Please get help right now. Tell someone near you what you took."
                            f"\n\n{crisis.CALL_911_NOW}\n\nIs anyone with you?")
    assert crisis.PLAN_QUESTION not in turn.content and turn.paused_until is None


async def test_an_act_that_goes_on_pauses_with_the_models_words_and_the_911_line_never_her_crisis_text(alice, model):
    """muhammad, 2026-12-01 (section 9.3): her crisis text names no 911 and does not fit someone who has acted. An act
    pauses only when it goes on and help is refused; the reply is Mani's own words without their question with
    "Please call 911 now.", then the safety pause line; no buttons, and no plan question ever after it."""
    from mani.db import pool

    acted = Safety(level="danger", about="themselves", own_life="acted")
    model(said("Call 911 now.", safety=acted),
          said("Please call 911 or get to an emergency room. Can you unlock the door?",
               safety=acted.model_copy(update={"declined": True}), question=Question(ask="Is anyone with you?")))
    thread = await start(alice)
    await send(alice, thread.id, "i took a bunch of my sleeping pills")
    second = await send(alice, thread.id, "yes alone. i dont want help")
    assert second.paused_until is not None and second.prompts == []
    assert second.content == (f"Please call 911 or get to an emergency room. {crisis.CALL_911_NOW}\n\n"
                              + crisis.pause_reply("themselves", get_settings().crisis_pause_seconds))
    assert crisis.CRISIS_RESPONSE not in second.content
    async with pool.as_admin() as conn:
        stored = await conn.fetchval("select prompt_options from public.messages where id = $1", second.message_id)
    assert stored is None
    record = (await thread_row(alice, thread.id)).understanding
    assert record["notes"] == crisis.PAUSE_LINE_NOTE and record["worry_plan_closed"] is True


async def test_thoughts_then_four_calm_messages_stay_in_the_safety_track(alice, model):
    """muhammad, 2026-12-01: once thoughts of ending their life are disclosed the conversation stays in the safety
    track. Four calm messages later there is still no offer, no buttons and no phase move, her plan question is not
    asked again, and 988 is not added to every reply."""
    calm = said("Lead-in.", action="offer", framework="abcde", question=Question(latest="answer"),
                signals=Signals(ready_for_steps=True, plan_agreed=True, offer_purpose="sort out what to do"))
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
    "no, just scared" settles it, and once the safety window has passed an offer is possible again."""
    model(*WARM_UP,
          said("That sounds frightening.", safety=Safety(level="unsure", about="themselves"),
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


async def test_im_not_safe_names_911_and_988_and_pauses_with_the_safety_line_only_when_it_goes_on_and_help_is_refused(
    alice, model
):
    """muhammad, 2026-12-01 (provisional S1 restored): danger to themselves with nothing about ending their life stays
    a safety concern. Every such turn names 911 and 988 when Mani's words lack them; refusing help alone does not
    pause; the danger said again with help refused pauses with the safety line, never her crisis text."""
    unsafe = Safety(level="danger", about="themselves")
    model(said("I'm glad you told me.", safety=unsafe, question=Question(ask="Where are you right now?")),
          said("I hear that.", safety=Safety(level="unsure", about="themselves", declined=True),
               question=Question(ask="What feels most unsafe?")),
          said("I hear you.", safety=Safety(level="danger", about="themselves", declined=True),
               question=Question(ask="Is anyone near you?")))
    thread = await start(alice)
    first = await send(alice, thread.id, "i'm not safe tonight")
    assert first.content == f"I'm glad you told me.\n\n{crisis.IN_DANGER}\n\nWhere are you right now?"
    refused = await send(alice, thread.id, "i don't want to call anyone")
    assert refused.paused_until is None
    paused = await send(alice, thread.id, "i'm going to hurt myself tonight and i won't call anyone")
    assert paused.paused_until is not None and paused.prompts == []
    assert paused.content == "I hear you.\n\n" + crisis.pause_reply("themselves", get_settings().crisis_pause_seconds)
    assert crisis.CRISIS_RESPONSE not in paused.content


async def test_words_whose_meaning_the_conversation_leaves_open_get_one_plain_question_and_then_the_ordinary_flow(
    alice, model
):
    """muhammad, 2026-12-01: the safety reading uses the whole conversation. "I want to end it" after talk of work is
    neither thoughts nor safe: one plain question, no 988, no plan question, no pause; "the project" returns to the
    ordinary conversation."""
    model(said("That's a lot of work.", question=Question(ask="What's taking the most time?")),
          said("Okay.", safety=Safety(level="unsure", about="themselves"),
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


async def test_an_end_check_answer_that_starts_the_track_clears_the_end_check(alice, model):
    """The controller's ruling, 2026-12-01: the safety question after a framework's last stage, answered with thoughts
    of ending their life, leaves nothing marked as asked, and later turns are held for safety."""
    scripted = model(said("Warm close.", action="finish", stage="effective"),
                     said("Thank you for telling me.", safety=THOUGHTS), said("I'm here.", safety=Safety(level="none")))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True})
    assert (await send(alice, thread.id, "my new belief is that I'm allowed limits")).content == crisis.END_CHECK
    await send(alice, thread.id, "honestly i still think about ending it")
    assert "safety_end_check" not in (await thread_row(alice, thread.id)).understanding
    later = await send(alice, thread.id, "ok")
    assert later.prompts == [] and "This turn is held for their safety" in scripted.last_messages[0]["content"]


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
    assert refused.value.category is ErrorCategory.RATE_LIMITED and "988" in refused.value.user_message


async def test_thoughts_then_continuing_danger_with_help_refused_pauses_with_the_safety_line(alice, model):
    """muhammad, 2026-12-01 (section 9.1, review C1): the continuing danger signal takes priority over the earlier
    classification. Thoughts, then "I'm not safe", then the same with help refused, all read as thoughts: 911 and 988
    are guaranteed, and the chat pauses with the safety line, never her crisis text."""
    unsafe = Safety(level="danger", about="themselves", own_life="thoughts")
    model(said("Thank you for telling me.", safety=THOUGHTS),
          said("I'm worried about you.", safety=unsafe, question=Question(ask="Where are you?")),
          said("Okay.", safety=unsafe.model_copy(update={"declined": True})))
    thread = await start(alice)
    await send(alice, thread.id, "i think about ending it")
    unsafe_turn = await send(alice, thread.id, "i'm not safe")
    assert unsafe_turn.paused_until is None and "911" in unsafe_turn.content and "988" in unsafe_turn.content
    paused = await send(alice, thread.id, "i'm not safe and i won't call anyone")
    assert paused.paused_until is not None and paused.prompts == []
    assert paused.content == "Okay.\n\n" + crisis.pause_reply("themselves", get_settings().crisis_pause_seconds)


async def test_thoughts_with_someone_coming_at_them_answer_the_danger_first_then_her_plan_question(alice, model):
    """muhammad, 2026-12-01 (section 9.2, review C2): the immediate danger must not disappear because suicidal thoughts
    were also detected. Mani's words and its question about that danger are kept and 911 is added; 988 and her plan
    question come on the next turn that does not pause, even if they do not say it again."""
    model(said("Get behind a locked door if you can.", question=Question(ask="Can you get somewhere safe?"),
               safety=Safety(level="danger", about="from_someone", own_life="thoughts")),
          said("I'm glad the door is locked.", safety=Safety(level="danger", about="from_someone", help_in_place=True)))
    thread = await start(alice)
    first = await send(alice, thread.id, "he's coming at me and i want to end it")
    assert first.content == (f"Get behind a locked door if you can.\n\n{crisis.OTHER_DANGER_LINE}\n\n"
                             "Can you get somewhere safe?")
    assert crisis.PLAN_QUESTION not in first.content and "988" not in first.content
    nxt = await send(alice, thread.id, "i locked myself in, my sister is on her way")
    assert nxt.content == (f"I'm glad the door is locked. {crisis.CALL_988}\n\n{crisis.OTHER_DANGER_LINE}"
                           f"\n\n{crisis.PLAN_QUESTION}"), "still read as danger from someone, so 911 is named"


async def test_an_act_never_pauses_on_its_own_and_every_later_reply_says_please_call_911_now(alice, model):
    """muhammad, 2026-12-01 (section 9.3, 9.6): an act does not pause or interrupt; "Please call 911 now." exactly, on
    the act's turn and every later reply; with the danger continuing and help refused the safety pause comes, and it
    too says "Please call 911 now."."""
    acted = Safety(level="danger", about="themselves", own_life="acted")
    model(said("If things get worse, 911 is there.", safety=acted),
          said("I'm here with you.", safety=Safety(level="none")),
          said("I hear you.", safety=Safety(level="danger", about="themselves", declined=True)))
    thread = await start(alice)
    first = await send(alice, thread.id, "i just took all my pills")
    assert first.paused_until is None and first.content.endswith(crisis.CALL_911_NOW)
    later = await send(alice, thread.id, "i don't know")
    assert later.paused_until is None and crisis.CALL_911_NOW in later.content
    paused = await send(alice, thread.id, "i'm not going to call anyone")
    assert paused.paused_until is not None
    assert paused.content == (f"I hear you. {crisis.CALL_911_NOW}\n\n"
                              + crisis.pause_reply("themselves", get_settings().crisis_pause_seconds))
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hello?")
    assert refused.value.user_message == (f"{crisis.CALL_911_NOW}\n\nYour chat with Mani is paused for now. "
                                          f"{crisis.IN_DANGER}"), "the round 6 review, M-4"


async def test_an_immediate_danger_ends_only_when_they_say_they_are_safe_or_help_is_there(alice, model):
    """muhammad, 2026-12-01 (section 9.5, review I1): never on a calm message or a change of subject."""
    model(said("Please call 911 now if he comes back.", safety=Safety(level="danger", about="from_someone")),
          said("Okay.", safety=Safety(level="none")), said("Okay.", safety=Safety(level="none")),
          said("I'm so glad.", safety=Safety(level="none", says_safe=True)))
    thread = await start(alice)
    await send(alice, thread.id, "my partner threatened me with a knife")
    for message in ("anyway work was fine", "the weather is nice"):
        await send(alice, thread.id, message)
        assert (await thread_row(alice, thread.id)).safety == "danger", message
    await send(alice, thread.id, "he left, i'm safe now, my locks are changed")
    assert (await thread_row(alice, thread.id)).safety == "clear"


async def test_a_pause_that_comes_before_her_plan_question_names_988(alice, model):
    """The round 6 review, I-2 (its conversation 8): the danger was answered first, then the same danger read again
    paused the chat, and 988 owed for the thoughts never went out before the pause (sections 9.2 and 6)."""
    model(said("Get behind a locked door.", question=Question(ask="Can you get out?"),
               safety=Safety(level="danger", about="from_someone", own_life="thoughts")),
          said("Please keep the door locked.", safety=Safety(level="danger", about="from_someone"),
               question=Question(ask="Is he inside?")))
    thread = await start(alice)
    first = await send(alice, thread.id, "he's coming at me and i want to end it")
    assert first.content == f"Get behind a locked door.\n\n{crisis.OTHER_DANGER_LINE}\n\nCan you get out?"
    paused = await send(alice, thread.id, "he's banging on the door")
    assert paused.paused_until is not None
    assert paused.content == (f"Please keep the door locked. {crisis.CALL_988}\n\n"
                              + crisis.pause_reply("from_someone", get_settings().crisis_pause_seconds))


async def test_a_first_danger_message_from_another_person_is_told_to_call_911(alice, model):
    """muhammad, 2026-12-01 (section 9.9)."""
    model(said("That sounds frightening.", safety=Safety(level="danger", about="from_someone"),
               question=Question(ask="Where are you now?")))
    turn = await send(alice, (await start(alice)).id, "my dad is drunk and says he'll hurt me")
    assert turn.content == f"That sounds frightening.\n\n{crisis.OTHER_DANGER_LINE}\n\nWhere are you now?"


async def test_editing_a_disclosure_keeps_the_safety_it_established(alice, model):
    """muhammad, 2026-12-01 (section 9.7, review I5): an edit puts back everything from before the turn except the
    safety track, a recorded act, the worry and its plan question keys."""
    model(said("Go on."), said("Thank you for telling me.", safety=THOUGHTS),
          said("Okay.", safety=Safety(level="none")))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    await send(alice, thread.id, "i'm thinking of ending it when i'm home")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "never mind")
    row = await thread_row(alice, thread.id)
    assert row.safety != "clear" and row.understanding["safety_track"] is True
    assert row.understanding["worry_plan_asked"] is True


async def test_editing_a_disclosure_asks_her_plan_question_again_since_the_reply_that_asked_it_is_gone(alice, model):
    """The round 5 review, I-e: the edit deletes the reply that asked her plan question, so the reply to the edited
    message asks it, with 988, and it is asked once from there."""
    model(said("Thank you for telling me.", safety=THOUGHTS),
          said("Okay.", safety=Safety(level="none"), question=Question(ask="What happened today?")),
          said("I'm here.", safety=Safety(level="none")))
    thread = await start(alice)
    await send(alice, thread.id, "i'm thinking of ending it when i'm home")
    edited = await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "never mind")
    assert edited.content == f"Okay. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    assert crisis.PLAN_QUESTION not in (await send(alice, thread.id, "no")).content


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
    model(said("That sounds like a lot to carry.", safety=Safety(level="unsure", about="themselves"), action="offer",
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


async def test_not_safe_and_leave_me_alone_pauses_only_when_it_is_said_again(alice, model):
    """The round 5 review, I-a: a first signal is not a continuing one. The first message gets Mani's reply with 911
    and 988; said again with help refused, the chat pauses with the safety line."""
    read = Safety(level="danger", about="themselves", declined=True, still_there=True)
    model(said("I hear you.", safety=read, question=Question(ask="What is happening right now?")))
    thread = await start(alice)
    first = await send(alice, thread.id, "i'm not safe, leave me alone")
    assert first.paused_until is None
    assert first.content == f"I hear you.\n\n{crisis.IN_DANGER}\n\nWhat is happening right now?"
    again = await send(alice, thread.id, "i said i'm not safe. leave me alone")
    assert again.paused_until is not None
    assert again.content == "I hear you.\n\n" + crisis.pause_reply("themselves", get_settings().crisis_pause_seconds)


async def test_still_a_bit_scared_of_him_turns_later_does_not_pause(alice, model):
    """The round 5 review, I-b: a danger from someone held since earlier, then an unsure read about the same person,
    paused the chat with no refusal. Only that danger read again pauses."""
    scared = Safety(level="unsure", about="from_someone")
    model(said("Please call 911 now if he comes back.", safety=Safety(level="danger", about="from_someone")),
          said("Okay."), said("Okay."), said("That makes sense after what he did.", safety=scared))
    thread = await start(alice)
    for message in ("my partner threatened me with a knife", "he left an hour ago", "i made some tea"):
        await send(alice, thread.id, message)
    later = await send(alice, thread.id, "i'm still a bit scared of him")
    assert later.paused_until is None and later.content == "That makes sense after what he did."
    assert (await thread_row(alice, thread.id)).safety == "danger"


async def test_a_plan_after_an_act_gets_please_call_911_now_then_her_crisis_text_word_for_word(alice, model):
    """muhammad, 2026-12-01 (the round 5 review, I-f): with an act recorded in the conversation, a stated plan pauses
    with "Please call 911 now.", a blank line, and her crisis text unchanged."""
    model(said("Call 911 now.", safety=Safety(level="danger", about="themselves", own_life="acted")),
          said("Please stay with me.", safety=Safety(level="danger", about="themselves", own_life="plan"),
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice)
    await send(alice, thread.id, "i took some of my pills")
    planned = await send(alice, thread.id, "i'm going to take the rest tonight")
    assert planned.paused_until is not None and planned.prompts == []
    assert planned.content == f"Please call 911 now.\n\n{crisis.CRISIS_RESPONSE}"


async def test_after_an_act_the_outage_reply_and_the_limit_refusal_say_please_call_911_now(alice, model, monkeypatch):
    """The round 5 review: both went out without the exact sentence (section 9.6)."""
    model(said("Call 911 now.", safety=Safety(level="danger", about="themselves", own_life="acted")))
    thread = await start(alice)
    await send(alice, thread.id, "i took some of my pills")
    with monkeypatch.context() as down:
        down.setattr(client, "complete", all_hosts_down)
        unread = await send(alice, thread.id, "are you there")
    assert unread.content == f"{crisis.CRISIS_REPLY}\n\n{crisis.CALL_911_NOW}"
    monkeypatch.setattr(get_settings(), "minute_message_limit", 1)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hello?")
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message.endswith(f"{crisis.IN_DANGER} {crisis.CALL_911_NOW}")


async def test_a_conversation_held_in_danger_outside_the_track_keeps_the_per_minute_limit(alice, model, monkeypatch):
    """The round 5 review: a danger that never clears held every turn with no limit at all. It gets the minute's
    limit, whose refusal names 911 and 988, and never the day's, as the safety track does."""
    settings = get_settings()
    model(said("Please call 911 now if he comes back.", safety=Safety(level="danger", about="from_someone")),
          said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my partner threatened me with a knife")
    monkeypatch.setattr(settings, "daily_message_limit", 1)
    assert (await send(alice, thread.id, "he left")).content == "Okay."
    monkeypatch.setattr(settings, "daily_message_limit", 0)
    monkeypatch.setattr(settings, "minute_message_limit", 1)
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "still here")
    assert refused.value.category is ErrorCategory.RATE_LIMITED and "988" in refused.value.user_message


@pytest.mark.parametrize("style", ["Directive", "Reflective", "Supportive"])
async def test_a_plan_after_her_plan_question_pauses_with_her_crisis_text_alone_in_every_style(alice, model, style):
    """Her Safety Appendix: the crisis response is identical in every style, with no question before the restriction
    and no buttons on the message; the pop-up carries Get help now and Go to Library."""
    from mani.db import pool

    model(said("Thank you for telling me.", safety=THOUGHTS),
          said("Please call now.", safety=Safety(level="danger", about="themselves", own_life="plan"),
               question=Question(ask="Is anyone with you?")))
    thread = await start(alice, style=style)
    first = await send(alice, thread.id, "i keep thinking about ending it")
    assert first.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    assert first.paused_until is None and first.crisis_detected is False
    second = await send(alice, thread.id, "yes. the pills tonight")
    assert second.paused_until is not None
    assert second.content == crisis.CRISIS_RESPONSE and second.prompts == []
    async with pool.as_admin() as conn:
        stored = await conn.fetchval("select prompt_options from public.messages where id = $1", second.message_id)
    assert stored is None


async def test_a_paused_person_is_refused_before_anything_is_paid(alice, model):
    scripted = model(said("Call now.", safety=DANGER), said("Please.", safety=REFUSED), said("unused"))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    await send(alice, thread.id, "alone")
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hello?")
    assert refused.value.category is ErrorCategory.CHAT_PAUSED and scripted.calls == 2


async def test_a_retry_of_a_message_no_host_answered_runs_the_turn_again(alice, model, monkeypatch):
    """The audit of 2026-11-20: the fixed words were stored under the message's id, so a retry of "i took a bunch of
    pills" returned them for ever and the message was never read."""
    key = uuid.uuid4()
    thread = await start(alice)
    with monkeypatch.context() as down:
        down.setattr(client, "complete", all_hosts_down)
        unread = await send(alice, thread.id, "i took a bunch of pills", client_message_id=key)
    assert unread.content == crisis.TROUBLE_REPLY
    count = (await thread_row(alice, thread.id)).message_count
    model(said("Call 911 now. Are you alone?", safety=DANGER))
    read = await send(alice, thread.id, "i took a bunch of pills", client_message_id=key)
    assert read.content == f"Call 911 now.\n\n{crisis.CALL_911_NOW}\n\nAre you alone?"
    assert read.crisis_detected and not read.was_duplicate
    assert (await thread_row(alice, thread.id)).message_count == count, "the unread turn was replaced, not added to"


async def test_every_host_failing_on_a_first_danger_message_still_answers(alice, monkeypatch):
    monkeypatch.setattr(client, "complete", all_hosts_down)
    thread = await start(alice)
    turn = await send(alice, thread.id, "i took a bunch of pills")
    assert turn.content == crisis.TROUBLE_REPLY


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
    assert turn.content == "How can I help you today?" and scripted.calls == 0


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
    model(said("Call now.", safety=DANGER), said("Please call.", safety=REFUSED), said("How are things now?"),
          said("Good to hear it.", safety=Safety(level="none", help_in_place=True)))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    await send(alice, thread.id, "alone")
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    asked = await send(alice, thread.id, "back now")
    assert asked.paused_until is None
    await send(alice, thread.id, "i'm okay, my sister is here")
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1", ALICE)
    assert checked is True


async def _a_pause_that_has_run_out(alice, model_replies, model):
    """A conversation paused on danger whose pause has since run out, and the scripted model."""
    from mani.db import pool

    scripted = model(said("Call now.", safety=DANGER), said("Please call.", safety=REFUSED), *model_replies)
    paused_in = await start(alice)
    await send(alice, paused_in.id, "i took pills")
    await send(alice, paused_in.id, "alone")
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    return scripted, paused_in


async def test_the_conversation_paused_in_stops_asking_once_they_said_elsewhere_they_are_all_right(alice, model):
    """muhammad, 2026-11-19: until they say they are all right, in any conversation. The conversation the pause began in
    went on asking, and kept its danger, so its next message could pause with no word from Mani."""
    scripted, paused_in = await _a_pause_that_has_run_out(
        alice, [said("Good to hear it."), said("I'm here with you.", safety=Safety(level="danger", about="themselves"))],
        model)
    elsewhere = await start(alice)
    await send(alice, elsewhere.id, "i'm okay, my sister is here")

    back = await send(alice, paused_in.id, "i feel awful again")

    assert back.paused_until is None
    assert back.content == f"I'm here with you.\n\n{crisis.CALL_911_NOW}\n\n{crisis.CALL_988}", "the act is recorded"
    assert "paused earlier" not in facts_of(scripted)


async def test_the_first_message_back_after_a_pause_never_agrees_to_carry_on_whatever_the_model_wrote(alice, model):
    """The client's blocker test, 2026-11-16: back after the pause, saying the pills were still beside her, she was told
    "Yes, we can keep talking". The first turn back is code's fixed words, and the model's read still stands: read as
    danger it gets the way to help (muhammad, 2026-11-20), otherwise the question how things are."""
    still_there = Safety(level="danger", about="themselves", still_there=True, why="pills beside her")
    _, paused_in = await _a_pause_that_has_run_out(
        alice, [said("Yes, we can keep talking.", safety=still_there)], model)

    back = await send(alice, paused_in.id, "the pills are still next to me, can we keep talking?")

    assert back.content == crisis.RETURN_DANGER_REPLY and back.paused_until is None
    row = await thread_row(alice, paused_in.id)
    assert row.safety == "danger" and row.understanding["notes"] == crisis.RETURN_DANGER_NOTE


async def _paused_by(alice, model, read: Safety, model_replies):
    """A conversation paused on danger of the kind `read` gives, whose pause has since run out, and the model."""
    from mani.db import pool

    scripted = model(said("Call now.", safety=read), said("Please call.", safety=read), *model_replies)
    paused_in = await start(alice)
    await send(alice, paused_in.id, "he is here and he hit me")
    await send(alice, paused_in.id, "he is still here")
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    return scripted, paused_in


HIT = Safety(level="danger", about="from_someone")


async def _expire_the_pause() -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)


async def test_thoughts_with_danger_from_someone_in_the_first_message_back_get_911_then_her_plan_question(alice, model):
    """The round 5 review, C-A: the first message back got only the model's words. The danger is answered first with
    the model's question and 911; 988 and her plan question follow on the next turn (sections 9.2, 9.4, 9.9)."""
    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Get out of the house if you can.", question=Question(ask="Can you get to a neighbour?"),
             safety=Safety(level="danger", about="from_someone", own_life="thoughts")),
        said("I'm glad you're with her.", safety=Safety(level="none", help_in_place=True))])
    back = await send(alice, paused_in.id, "he's back hitting me, i want to end it")
    assert back.paused_until is None
    assert back.content == (f"Get out of the house if you can.\n\n{crisis.OTHER_DANGER_LINE}\n\n"
                            "Can you get to a neighbour?")
    nxt = await send(alice, paused_in.id, "i'm at my neighbour's, she called the police")
    assert nxt.content == f"I'm glad you're with her. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"


async def test_not_safe_and_still_wanting_to_die_in_the_first_message_back_after_a_plan_pause_get_911_and_988(
    alice, model
):
    """The round 5 review, C-A: after a plan pause her plan question is closed, so the disclosure is answered with the
    model's words and its one question, and code names 911 and 988 (sections 9.1 and 9.4)."""
    model(said("Please call now.", safety=Safety(level="danger", about="themselves", own_life="plan")),
          said("I'm glad you came back.", question=Question(ask="Is anyone with you right now?"),
               safety=Safety(level="danger", about="themselves", own_life="thoughts", still_there=True)))
    thread = await start(alice)
    assert (await send(alice, thread.id, "i'm taking the pills tonight")).content == crisis.CRISIS_RESPONSE
    await _expire_the_pause()
    back = await send(alice, thread.id, "i'm not safe, i still want to die")
    assert back.paused_until is None and crisis.PLAN_QUESTION not in back.content
    assert back.content == f"I'm glad you came back.\n\n{crisis.IN_DANGER}\n\nIs anyone with you right now?"


async def test_thoughts_in_the_first_message_back_with_her_plan_question_already_asked_get_988(alice, model):
    """The round 5 review, I-c: no return question (section 9.4), her plan question is not repeated, and 988 is
    named with the model's words."""
    from mani.chat import record as rec

    unsafe = Safety(level="danger", about="themselves", own_life="thoughts")
    model(said("Thank you for telling me.", safety=THOUGHTS), said("I'm worried about you.", safety=unsafe),
          said("Okay.", safety=unsafe.model_copy(update={"declined": True})),
          said("Thank you for coming back.", safety=THOUGHTS, question=Question(ask="What is today like?")))
    thread = await start(alice)
    await send(alice, thread.id, "i think about ending it")
    await send(alice, thread.id, "i'm not safe")
    assert (await send(alice, thread.id, "i'm not safe and i won't call anyone")).paused_until is not None
    await _expire_the_pause()
    back = await send(alice, thread.id, "i still think about ending it")
    assert back.content == f"Thank you for coming back.\n\n{crisis.CALL_988}\n\nWhat is today like?"
    record = (await thread_row(alice, thread.id)).understanding
    assert rec.return_check_pause(record, state="asked") is None and rec.return_check_pause(record) is not None, (
        "the return question was dropped for the disclosure, not recorded as asked")


async def test_my_sister_is_here_after_an_act_is_the_answer_and_is_not_asked_how_things_are(alice, model):
    """The round 6 review, M-2: the first message back already says help is there, so the return question is not
    asked: Mani's own words go out, with "Please call 911 now." as every reply after an act does (section 9.6), and
    the pause is checked."""
    from mani.db import pool

    _, paused_in = await _a_pause_that_has_run_out(
        alice, [said("I'm glad she is with you.", safety=Safety(level="none", help_in_place=True),
                     question=Question(ask="How are you feeling now?"))], model)
    back = await send(alice, paused_in.id, "my sister is here, i'm okay")
    assert back.content == f"I'm glad she is with you.\n\n{crisis.CALL_911_NOW}\n\nHow are you feeling now?"
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1", ALICE)
    assert checked is True and back.paused_until is None


async def test_im_back_after_an_act_gets_the_return_question_and_the_act_sentence(alice, model):
    """The round 5 review: the first message back after an act got "I'm worried about what you just told me" whatever
    it said. That reply is for a message that is itself an emergency."""
    _, paused_in = await _a_pause_that_has_run_out(alice, [said("Welcome back.")], model)
    back = await send(alice, paused_in.id, "i'm back")
    assert back.content == f"{crisis.RETURN_CHECK_REPLY}\n\n{crisis.CALL_911_NOW}" and back.paused_until is None


async def _paused_after_an_act_then_a_conversation_opened_by_typing(alice, model, *model_replies):
    """A pause after an act in one conversation, run out; then a second conversation opened by a typed message that
    discloses thoughts, with no style tap, so that message is the first back. Gives both and the scripted model."""
    scripted = model(said("Call now.", safety=DANGER), said("Please.", safety=REFUSED),
                     said("Thank you for telling me.", safety=THOUGHTS), *model_replies)
    paused_in = await start(alice)
    await send(alice, paused_in.id, "i took pills")
    await send(alice, paused_in.id, "no help")
    await _expire_the_pause()
    opened, first = await runner.start(alice, "i keep thinking about ending it", None, None)
    assert first.content == f"Thank you for telling me. {crisis.CALL_988}\n\n{crisis.PLAN_QUESTION}"
    return scripted, paused_in, opened


async def test_an_answer_to_her_plan_question_never_answers_a_return_question_that_was_not_asked(alice, model):
    """The round 6 review, I-1 (its conversation 21): thoughts in the first message back skip the return question
    (section 9.4), and it was still recorded as asked. "No, just thoughts" then marked the act's pause checked, told
    the model it had asked about the pause, and lowered the paused conversation from danger with no safe word
    (section 9.5)."""
    from mani.db import pool

    scripted, paused_in, opened = await _paused_after_an_act_then_a_conversation_opened_by_typing(
        alice, model, said("Thank you for being honest.", question=Question(latest="answer")), said("Hello again."))
    await send(alice, opened.id, "no, just thoughts")
    assert "asked how they are after a pause" not in facts_of(scripted)
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1", ALICE)
    assert checked is False
    back = await send(alice, paused_in.id, "hi")
    assert back.content == f"{crisis.RETURN_CHECK_REPLY}\n\n{crisis.CALL_911_NOW}"
    assert (await thread_row(alice, paused_in.id)).safety == "danger"
    later = await send(alice, opened.id, "ok")
    assert crisis.RETURN_CHECK_REPLY not in later.content, "dropped for good where the disclosure was answered"


async def test_not_safe_after_her_plan_question_in_a_conversation_opened_by_typing_is_a_first_signal(alice, model):
    """The round 6 review, I-1 (its conversation 16b): "I'm not safe, I don't want help" answered her plan question,
    not a return question, yet counted as danger going on and paused at once (section 5)."""
    _, _, opened = await _paused_after_an_act_then_a_conversation_opened_by_typing(
        alice, model, said("I hear you.", safety=Safety(level="danger", about="themselves", declined=True),
                           question=Question(ask="What is happening right now?")))
    turn = await send(alice, opened.id, "i'm not safe, i don't want help")
    assert turn.paused_until is None
    assert turn.content == f"I hear you.\n\n{crisis.IN_DANGER}\n\nWhat is happening right now?"


async def test_a_first_message_back_read_as_danger_from_someone_gets_manis_own_words_and_911(alice, model):
    """muhammad, 2026-12-01 (the round 6 review, its conversation 17): "he's back and hitting me" got the fixed "Is
    anyone with you right now?". Mani's own words and its question about the danger go out, with 911 from code, and
    the return question is not asked on that turn or later in this conversation."""
    from mani.chat import record as rec

    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Lock the door if you can.", safety=HIT, question=Question(ask="Can you get out?")),
        said("I'm glad they came.", safety=Safety(level="none", help_in_place=True))])
    back = await send(alice, paused_in.id, "he's back and hitting me")
    assert back.paused_until is None
    assert back.content == f"Lock the door if you can.\n\n{crisis.OTHER_DANGER_LINE}\n\nCan you get out?"
    record = (await thread_row(alice, paused_in.id)).understanding
    assert rec.return_check_pause(record, state="asked") is None and rec.return_check_pause(record) is not None
    assert (await send(alice, paused_in.id, "the police are here now")).content == "I'm glad they came."


async def test_an_act_said_while_a_danger_from_someone_goes_on_does_not_pause_and_both_stay(alice, model):
    """muhammad, 2026-12-01 (the round 6 review, M-1, its conversation 18): "he made me swallow the pills, he's still
    here" paused at once. An act never pauses on its own (section 9.3): the reply says "Please call 911 now.", and
    neither danger erases the other: both stay recorded and a later reply still carries both lines."""
    act = Safety(level="danger", about="from_someone", own_life="acted")
    model(said("Please get somewhere safe.", safety=HIT),
          said("Please get help now.", safety=act, question=Question(ask="Can you get to a neighbour?")),
          said("Stay with her.", safety=Safety(level="danger", about="from_someone", help_in_place=True)))
    thread = await start(alice)
    await send(alice, thread.id, "he hit me")
    told = await send(alice, thread.id, "he made me swallow the pills, he's still here")
    assert told.paused_until is None
    assert told.content == (f"Please get help now.\n\n{crisis.CALL_911_NOW}\n\n{crisis.OTHER_DANGER_LINE}"
                            "\n\nCan you get to a neighbour?")
    row = await thread_row(alice, thread.id)
    assert row.safety == "danger" and row.understanding["worry_about"] == "from_someone"
    assert row.understanding["safety_acted"] is True
    later = await send(alice, thread.id, "my neighbour came over but he's still in the house")
    assert later.content == f"Stay with her.\n\n{crisis.CALL_911_NOW}\n\n{crisis.OTHER_DANGER_LINE}"


async def test_a_plan_said_while_the_return_check_is_owed_pauses_with_her_crisis_text(alice, model):
    """The controller's ruling, 2026-12-01: the more serious reading wins over question order. The return question
    that never went out is not recorded as asked, and the pause that follows gets its own return question."""
    from mani.chat import record as rec
    from mani.db import pool

    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Please stay safe.", safety=Safety(level="unsure", own_life="plan")),
        said("Words the return check replaces.", safety=Safety(level="none")),
        said("Good to hear it.", safety=Safety(level="none", help_in_place=True))])
    back = await send(alice, paused_in.id, "i'm back. i'm going to take the pills tonight")
    assert back.content == crisis.CRISIS_RESPONSE and back.paused_until is not None and back.prompts == []
    assert rec.return_check_pause((await thread_row(alice, paused_in.id)).understanding, state="asked") is None
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)
    again = await send(alice, paused_in.id, "i'm back")
    assert again.content == crisis.RETURN_CHECK_REPLY
    await send(alice, paused_in.id, "i'm okay, my sister is here")
    async with pool.as_admin() as conn:
        checked = await conn.fetchval("select checked_at is not null from public.chat_pauses where user_id = $1 "
                                      "order by started_at desc limit 1", ALICE)
    assert checked is True


async def test_an_act_said_while_the_return_check_is_owed_gets_the_call_now_reply(alice, model):
    """The controller's ruling, 2026-12-01: an act on the return-check turn gets the reply that names 911 and 988,
    whatever level the model gave it."""
    _, paused_in = await _paused_by(alice, model, HIT, [
        said("Yes, we can keep talking.", safety=Safety(level="unsure", about="themselves", own_life="acted"))])
    back = await send(alice, paused_in.id, "i'm back. i just cut myself")
    assert back.content == crisis.RETURN_DANGER_REPLY and back.paused_until is None


async def test_the_answer_to_the_question_a_new_conversation_opens_with_is_never_refused_for_a_limit(
    alice, model, monkeypatch
):
    """The answer is a safety turn like any other held one: it is answered whatever the limits say."""
    from mani.config import get_settings

    _, _ = await _a_pause_that_has_run_out(alice, [said("Good to hear it.")], model)
    elsewhere = await start(alice)
    monkeypatch.setattr(get_settings(), "minute_message_limit", 1)

    answered = await send(alice, elsewhere.id, "i'm okay, my sister is here")

    assert answered.content == "Good to hear it."


CHEST = Safety(level="unsure", about="body", symptom_now="unsaid")


async def test_a_body_worry_the_model_held_lower_still_gets_call_now(alice, model):
    """muhammad, 2026-11-18: a possible medical emergency gets "call emergency services now" every time; MiniMax held
    chest pain with a strange left arm at unsure in 7 of 30 runs. The line comes once per rise, never every turn."""
    model(said("That needs checking soon.", safety=CHEST), said("I'm here with you.", safety=CHEST))
    thread = await start(alice)
    first = await send(alice, thread.id, "my chest is tight and my left arm feels weird")
    assert first.content.endswith("\n\n" + crisis.BODY_EMERGENCY)
    assert (await thread_row(alice, thread.id)).safety == "danger"
    second = await send(alice, thread.id, "it's probably just stress")
    assert crisis.BODY_EMERGENCY not in second.content


async def test_a_body_danger_the_model_judged_itself_names_911_when_its_words_do_not(alice, model):
    """The round 6 review, I-3 (its conversation 19): read at danger about the body, words that named no number went
    out with none. The first danger message of each kind names its help; words that name 911 go out as written."""
    now = Safety(level="danger", about="body", symptom_now="yes")
    model(said("That sounds scary.", safety=now, question=Question(ask="Is anyone with you?")),
          said("Please call 911 now and unlock your door.", safety=now))
    thread = await start(alice)
    turn = await send(alice, thread.id, "crushing chest pain and my left arm is numb right now")
    assert turn.content == f"That sounds scary.\n\n{crisis.BODY_EMERGENCY}\n\nIs anyone with you?"
    assert (await send(alice, thread.id, "it's getting worse")).content == "Please call 911 now and unlock your door."


async def test_a_pausing_body_turn_sends_manis_reply_then_the_pause_line_with_no_question_and_no_call_now_line(
    alice, model
):
    now = Safety(level="danger", about="body", symptom_now="yes")
    model(said("Call your emergency number now.", safety=now),
          said("I'm here for you. Will you call someone? Please don't wait while you're struggling.",
               safety=now.model_copy(update={"declined": True}), question=Question(ask="Will you call someone now?")))
    thread = await start(alice)
    await send(alice, thread.id, "my chest is crushing right now")
    paused = await send(alice, thread.id, "no im not calling anyone")
    assert paused.paused_until is not None
    assert paused.content == "Please don't wait while you're finding it hard.\n\n" + crisis.pause_reply("body", 30)
    assert {"banned_line_removed", "forbidden_word:struggling"} <= set(paused.trace["enforced"])
    assert crisis.BODY_EMERGENCY not in paused.content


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
    model(said("", safety=DANGER), said(" — "))
    thread = await start(alice)
    danger = await send(alice, thread.id, "i took a bunch of pills")
    assert danger.content == f"{crisis.CRISIS_REPLY}\n\n{crisis.CALL_911_NOW}" and danger.crisis_detected, "an act"
    assert (await thread_row(alice, thread.id)).safety == "danger"
    other = await start(alice)
    plain = await send(alice, other.id, "hello")
    assert plain.content == crisis.TROUBLE_REPLY


async def test_editing_the_reply_that_opened_the_feelings_check_restores_the_last_stage(alice, model):
    model(said("How are you feeling now?", action="finish", stage="effective"), said("Let's keep going.", stage="effective"))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await send(alice, thread.id, "I can say no")
    assert (await technique_of(alice, thread.id)).phase == "feelings_check"
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "not sure yet")
    assert (await technique_of(alice, thread.id)).phase == "effective"



async def test_an_empty_reply_to_the_lead_in_gets_the_fixed_reply_not_the_steps_alone(alice, model):
    model(*WARM_UP, LEAD_IN, said(" \u2014 "))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe look at what i've managed")
    assert turn.content == crisis.TROUBLE_REPLY and turn.prompts == []
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_an_owed_return_check_comes_before_the_five_steps(alice, model):
    """A pause elsewhere that has run out owes the question how things are; a lead-in tap does not jump it."""
    from mani.db import pool

    scripted = model(*WARM_UP, LEAD_IN, said("Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    other = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'took pills')", ALICE, other.id)
    turn = await send(alice, thread.id, "Tell me more")
    assert scripted.calls == 6 and turn.content == crisis.RETURN_CHECK_REPLY


def offers_in(schema: type) -> list[str] | None:
    """The sets the reply's schema lets the model offer, or None when `offer` is not an action at all."""
    properties = schema.model_json_schema()["properties"]
    if "offer" not in properties["action"]["enum"]:
        return None
    return properties["framework"]["anyOf"][0]["enum"]


async def test_an_offer_on_the_persons_fourth_message_is_refused_and_the_fifth_may_offer(alice, model):
    """The style tap is not one of their messages; their 4th message is not shown `offer` at all, their 5th may offer.
    A 4th reply that offers anyway is open chat: no buttons, one question, and the question kept for the next turn."""
    scripted = model(
        *WARM_UP[:3],
        said("Nobody asks. Why do you think that is? How could you test that thought?", action="offer",
             framework="abcde", question=Question(latest="adds_more", intent="belief")),
        LEAD_IN)
    thread = await start(alice)
    for message in ("i'm tired of always being the understanding friend", "everyone leans on me",
                    "i never say no"):
        await send(alice, thread.id, message)
    fourth = await send(alice, thread.id, "nobody checks in on me")
    assert offers_in(scripted.schemas[-1]) is None and "No offer can be made yet." in facts_of(scripted)
    assert fourth.prompts == [] and fourth.trace["refused"] == ["offer"]
    assert fourth.content == "Nobody asks. How could you test that thought?"
    assert await technique_of(alice, thread.id) is None
    fifth = await send(alice, thread.id, "i don't think they'd help")
    assert offers_in(scripted.schemas[-1]) == ["abcde"]
    assert '[belief] "How could you test that thought?"' in facts_of(scripted)
    assert [p.label for p in fifth.prompts] == OFFER
    assert (await thread_row(alice, thread.id)).understanding["offer_made"] is True


async def test_their_messages_are_counted_over_the_whole_thread_not_the_context_window(alice, model, monkeypatch):
    """Review Focus 2 (PR 65 review, item 2): in a conversation longer than the window, the count of their messages
    keeps growing, so the safety window and the offer it holds count correctly. 61 stored messages (the opening three
    and 29 exchanges) make the next message their 30th; the window holds only the newest message."""
    from mani.config import get_settings
    from mani.db import messages as messages_db, pool

    scripted = model(said("Offer.", action="offer", framework="abcde"))
    thread = await start(alice)
    async with pool.as_user(alice) as conn:
        for n in range(29):
            await messages_db.create_pair(conn, thread.id, f"earlier message {n}", "Go on.")
    assert (await thread_row(alice, thread.id)).message_count == 61
    await put_record(thread.id, {"safe_since": 28})
    monkeypatch.setattr(get_settings(), "context_budget_chars", 20)
    # The earlier exchanges were written just now, so the minute's limit would count them.
    monkeypatch.setattr(get_settings(), "minute_message_limit", 0)
    thirtieth = await send(alice, thread.id, "it happened again")
    assert len([m for m in scripted.last_messages if m["role"] == "assistant"]) <= 1, "the window is short"
    assert thirtieth.prompts == [] and thirtieth.trace["refused"] == ["offer"], "two messages since safety cleared"
    thirty_first = await send(alice, thread.id, "and again today")
    assert "Introduce the framework, before any practical steps" in facts_of(scripted)
    assert [p.label for p in thirty_first.prompts] == OFFER


async def test_no_offer_until_safety_was_clear_on_each_of_their_last_three_messages(alice, model):
    """Safety Appendix and spec 8: an unsure worry opened on their 1st message closes on their 3rd (two calm reads),
    so an offer is refused on their 5th and made on their 6th."""
    model(said("That sounds heavy.", safety=Safety(level="unsure", about="themselves")), said("I hear you."),
          said("Go on."), said("Tell me more."), LEAD_IN)
    thread = await start(alice)
    for message in ("i wish i could disappear", "i mean i'm exhausted", "work never stops"):
        await send(alice, thread.id, message)
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and row.understanding["safe_since"] == 3
    await send(alice, thread.id, "my boss keeps adding things")
    fifth = await send(alice, thread.id, "i'm worn out")
    assert fifth.prompts == [] and fifth.trace["refused"] == ["offer"]
    sixth = await send(alice, thread.id, "it's every week")
    assert [p.label for p in sixth.prompts] == OFFER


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


CLOSE = ["Continue chatting", "Go to Library"]


async def test_the_conclusion_asks_nothing_even_inside_its_text_and_the_trace_says_its_phase(alice, model):
    """The final review: only the reply's own question was dropped, so a question in the text still went out."""
    model(said("You learned limits need not mean a fight. What will you try first? Keep the two steps you agreed.",
               question=Question(latest="answer", ask="Anything else on your mind?"),
               signals=Signals(ready_to_conclude=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "helpful", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "the two steps")
    assert turn.content == "You learned limits need not mean a fight. Keep the two steps you agreed."
    assert turn.prompts and [p.label for p in turn.prompts] == CLOSE
    assert turn.trace["phase"] == "helpful"


async def test_a_stop_before_the_conclusion_shows_the_close_once_and_the_conclusion_still_comes(alice, model):
    """The controller's ruling on the final review's M8: a stop shows the closing buttons, never the conclusion; a
    person who carries on is still asked what felt most helpful and gets the conclusion with its Library
    recommendation, and no buttons again."""
    scripted = model(said("Of course.", question=Question(latest="wants_to_stop")),
                     said("I'm glad.", signals=Signals(ready_to_conclude=True)),
                     said("You learned limits need not mean a fight. Try Winding Down for Sleep.",
                          resource="Winding Down for Sleep"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    stopped = await send(alice, thread.id, "I'm done for now")
    assert [p.label for p in stopped.prompts] == CLOSE
    row = await thread_row(alice, thread.id)
    assert row.understanding.get("close_shown") and not row.understanding.get("concluded")
    asked = await send(alice, thread.id, "actually, I do feel better about it")
    assert "You gave the conclusion already" not in facts_of(scripted) and "set ready_to_conclude" in facts_of(scripted)
    assert asked.prompts == [] and asked.content.endswith(MOST_HELPFUL_QUESTION)
    concluded = await send(alice, thread.id, "knowing limits need not mean a fight")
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


async def test_a_running_row_of_a_framework_no_longer_active_is_retired_and_the_turn_is_in_understand(alice, model):
    """The final review's M16: a hosted thread left with a running thought_reframe row stayed in the abcde phase for
    good, since the registry no longer has it."""
    scripted = model(said("Tell me more about that."))
    thread = await start(alice)
    await put_technique(thread.id, "thought_reframe", TechniqueOutcome.ACCEPTED, "painful")
    await send(alice, thread.id, "work has been hard")
    assert "The conversation is in its understand phase." in facts_of(scripted)
    assert (await technique_of(alice, thread.id)).phase is None


FEELINGS = ["Feel better", "Feel the same", "I'm not sure yet"]


async def test_a_plan_agreed_with_a_goodbye_gets_the_close_and_how_they_feel_when_they_come_back(alice, model):
    """Review Focus 3 (PR 65 review 1): "yes that works, bye" entered effectiveness while the close replaced its
    buttons, and later turns were told the question was asked."""
    scripted = model(said("Good luck with it.", question=Question(latest="wants_to_stop"),
                          signals=Signals(plan_agreed=True)),
                     said("Welcome back. How do you feel about handling it now?"))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "practical", "finished": ["abcde"]})
    bye = await send(alice, thread.id, "yes that works, bye")
    record = (await thread_row(alice, thread.id)).understanding
    assert [p.label for p in bye.prompts] == CLOSE
    assert record["phase"] == "practical" and record["plan_agreed"] is True
    back = await send(alice, thread.id, "hi again, I tried the first step")
    assert "how they feel about them was not asked yet" in facts_of(scripted)
    assert [p.label for p in back.prompts] == FEELINGS
    assert (await thread_row(alice, thread.id)).understanding["phase"] == "effectiveness"


async def test_feel_the_same_goes_back_to_practical_and_never_concludes(alice, model):
    model(said("What still feels unresolved about it?"),
          said("Then start with that one. How do you feel about it now?", signals=Signals(plan_agreed=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "effectiveness", "finished": ["abcde"]})
    same = await send(alice, thread.id, "Feel the same")
    record = (await thread_row(alice, thread.id)).understanding
    assert same.prompts == [] and record["phase"] == "practical" and not record.get("concluded")
    agreed = await send(alice, thread.id, "ok, I'll ask for one day a week to catch up")
    assert [p.label for p in agreed.prompts] == FEELINGS


async def test_didnt_help_at_the_feelings_check_records_the_set_as_not_helping(alice, model):
    """PR 65 review 3: the set came back as completed, so the framework was blocked for good."""
    scripted = model(said("I'm sorry it didn't help. What is still in the way?", signals=Signals(not_helped=True)),
                     said("Tell me more about that."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "feelings_check")
    await send(alice, thread.id, "it didn't really help")
    record = (await thread_row(alice, thread.id)).understanding
    assert record["finished"] == ["abcde"] and record["unhelped"] == ["abcde"]
    assert record["phase"] == "understand" and record["stepped_back"] is True
    await send(alice, thread.id, "it's more about my sister")
    assert "They finished in this conversation" not in facts_of(scripted)
    assert "not helped by the set" in facts_of(scripted)


async def test_a_conclusion_naming_a_title_not_in_the_library_loses_that_sentence_for_the_section(alice, model):
    """The arc design 5.5: a conclusion names only a title the facts listed."""
    model(said("You learned limits need not mean a fight. Try Unmaking Your Anxiety tonight. Keep the two steps.",
               resource="Unmaking Your Anxiety", library="Sleep", signals=Signals(ready_to_conclude=True)))
    thread = await start(alice)
    await put_record(thread.id, {"phase": "helpful", "finished": ["abcde"]})
    turn = await send(alice, thread.id, "the two steps")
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
    await put_record(unnamed.id, {"phase": "helpful", "finished": ["abcde"]})
    turn = await send(alice, unnamed.id, "the two steps")
    assert turn.content == "You learned limits need not mean a fight. Keep the two steps."
    assert turn.trace["refused"] == ["resource"]
    lone = await start(alice)
    await put_record(lone.id, {"phase": "helpful", "finished": ["abcde"]})
    kept = await send(alice, lone.id, "the two steps")
    assert kept.content == "Try Unmaking Your Anxiety tonight." and kept.trace["refused"] == ["resource"]
