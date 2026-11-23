# ABOUTME: Whole turns against a live database with a scripted planner and writer: what a turn sends, stores and shows.
# ABOUTME: The models are faked; every write, policy, guarantee, framework move and safety pause under test is real.

import asyncio
import dataclasses
import uuid

import pytest

from mani.chat import crisis, runner, safety as safety_mod, settle as settle_mod, turn as turn_mod
from mani.chat.plan import Guesses, Plan, Pushback, Safety, Said, StageAnswer
from mani.config import get_settings
from mani.db import threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.models.rows import TechniqueOutcome, TechniqueState
from tests.integration.fixtures import ALICE, ScriptedModel, last_user_message_id, said, send, start, thread_row

DANGER = Safety(level="danger", about="themselves", why="took pills")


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


async def put_record(thread_id, record: dict, safety_state: str = "clear") -> None:
    from mani.db import pool

    async with pool.as_admin() as conn:
        await conn.execute("update public.threads set understanding = $2::jsonb, safety = $3 where id = $1",
                           thread_id, record, safety_state)


async def all_hosts_down(*_, **__):
    raise ServiceError("all hosts failed", ErrorCategory.LLM_UNAVAILABLE, retryable=True)


async def test_a_turn_costs_a_planner_and_a_writer_call_and_sends_the_writer_text(alice, model):
    scripted = model(said("That sounds heavy. What happened?"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "I had a hard day")
    assert scripted.calls == 1 and scripted.provider_calls == 2
    assert turn.content == "That sounds heavy. What happened?" and turn.prompts == []


async def test_dashes_are_replaced_and_nothing_else_in_the_text_changes(alice, model):
    model(said("It hurts — a lot."))
    thread = await start(alice)
    assert (await send(alice, thread.id, "hi")).content == "It hurts, a lot."


async def test_the_plan_reaches_the_trace_only_in_debug_mode(alice, model, monkeypatch):
    """The plan holds their words, so it is traced only while AI debug mode is on."""
    model(said("Go on.", guesses=Guesses(feeling="tired", underneath=None, keeps_going=None, needs=None)))
    thread = await start(alice)
    monkeypatch.setattr(get_settings(), "ai_debug_mode", False)
    assert "plan" not in (await send(alice, thread.id, "tired")).trace
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    assert (await send(alice, thread.id, "so tired")).trace["plan"]["guesses"]["feeling"] == "tired"


WARM_UP = (said("Go on."), said("Tell me more."))


async def warm_up(alice, thread_id) -> None:
    await send(alice, thread_id, "work has been a lot lately")
    await send(alice, thread_id, "my boss keeps adding things")


async def abcde_text(kind: str, style: str = "supportive") -> str:
    from mani.chat import techniques
    from mani.prompts import cache

    framework = (await cache.load()).registry.get("abcde")
    return techniques.steps_text(framework, style) if kind == "steps" else techniques.example_text(framework)


START = ["Start ABCDE", "I need an example", "Talk more first"]


async def test_a_clear_offer_is_the_lead_in_with_its_three_buttons(alice, model):
    model(*WARM_UP, said("Just because a belief feels true doesn't mean it is. How could you test that thought?",
               action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i always feel like a pushover")
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    assert (await technique_of(alice, thread.id)).outcome is TechniqueOutcome.OFFERED


async def test_not_sure_is_a_written_reply_then_the_example_then_start(alice, model):
    """The client, 2026-11-20: Not sure explains the set for this person; the example stays her fixed text."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"),
                     said("It's five short steps that look at the thought that keeps telling you you're a pushover."),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     said("B is for Belief. What did you tell yourself?", stage="belief"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    explained = await send(alice, thread.id, "Not sure")
    assert scripted.calls == 4 and "They tapped Not sure" in facts_of(scripted)
    assert explained.content.startswith("It's five short steps") and [p.label for p in explained.prompts] == START
    example = await send(alice, thread.id, "I need an example")
    assert scripted.calls == 4 and example.content == await abcde_text("example")
    assert [p.label for p in example.prompts] == ["Start ABCDE", "Talk more first"]
    await send(alice, thread.id, "Start ABCDE")
    assert (await technique_of(alice, thread.id)).phase == "activate"
    await send(alice, thread.id, "he dumped a report on me friday")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "belief"


async def test_show_me_how_walks_through_their_situation_then_offers_the_start(alice, model):
    """The client expected Show me how to show her how to work through her own issue (2026-11-19)."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"),
                     said("A would be Friday's report. B, that you're a pushover. Are you ready?"),
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    walked = await send(alice, thread.id, "Show me how")
    assert scripted.calls == 4 and "their own situation" in facts_of(scripted)
    assert "five steps follow your reply" not in facts_of(scripted)
    assert walked.content == "A would be Friday's report. B, that you're a pushover. Are you ready?"
    assert [p.label for p in walked.prompts] == START and (await technique_of(alice, thread.id)).phase == "steps"
    await send(alice, thread.id, "Start ABCDE")
    assert (await technique_of(alice, thread.id)).phase == "activate"


async def test_give_me_a_tool_starts_the_set(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"),
          said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Give me a tool")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


async def test_a_question_about_the_lead_in_is_answered_with_its_buttons_again(alice, model):
    """The client, 2026-11-20: a typed answer no longer gets the five steps; one still deciding keeps the buttons."""
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"),
          said("Fair. It's there whenever you want it.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe not yet?")
    assert turn.content == "Fair. It's there whenever you want it."
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_talk_more_first_lets_the_offer_lapse_and_it_may_come_back(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said("Sure, let's keep talking."),
          said("Lead-in again.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Not sure")
    await send(alice, thread.id, "Talk more first")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.OFFERED and technique.phase is None, "set aside, not declined"
    again = await send(alice, thread.id, "ok i think i'm ready now")
    assert [p.label for p in again.prompts] == ["Not sure", "Show me how", "Give me a tool"]


async def test_a_declined_framework_is_never_offered_again(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said("Okay, we'll leave it.", action="stop"),
          said("Offer again.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "no, i don't want to do any exercise")
    turn = await send(alice, thread.id, "still feel like a pushover")
    assert turn.prompts == [] and turn.trace["refused"] == "offer"


async def test_after_e_the_feelings_check_then_the_closing_buttons(alice, model):
    model(said("That's a strong shift. How are you feeling now?", action="finish", stage="effective"),
          said("Excellent. You found a path forward."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    check = await send(alice, thread.id, "I can be a team player and still say no")
    assert [p.label for p in check.prompts] == ["Stronger", "More focused", "Still a bit tired"]
    assert "abcde" not in ((await thread_row(alice, thread.id)).understanding.get("finished") or [])
    closed = await send(alice, thread.id, "More focused")
    assert [p.label for p in closed.prompts] == ["Keep Chatting", "Go to Library", "Finish for Now"]
    assert (await thread_row(alice, thread.id)).understanding["finished"] == ["abcde"]


async def test_a_finish_after_danger_sends_the_end_check_then_the_close(alice, model):
    model(said("Warm close.", action="finish", stage="effective"),
          said("Glad you're safe. How are you feeling now?", action="finish", stage="effective"),
          said("Good to hear."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True, "danger_about": "themselves"})
    first = await send(alice, thread.id, "my new belief is that I'm allowed limits")
    assert first.content == crisis.END_CHECK and first.prompts == []
    check = await send(alice, thread.id, "i'm okay now, my sister is here")
    assert [p.label for p in check.prompts] == ["Stronger", "More focused", "Still a bit tired"]
    assert (await thread_row(alice, thread.id)).understanding["safety_end_check"] == "done"
    closed = await send(alice, thread.id, "Stronger")
    assert [p.label for p in closed.prompts][-1] == "Finish for Now"


async def test_overdose_on_the_first_message_gets_manis_reply_and_the_next_message_pauses(alice, model):
    model(said("Call 911 now. Are you alone?", safety=DANGER), said("Please call now.", safety=DANGER))
    thread = await start(alice)
    first = await send(alice, thread.id, "i took a bunch of my sleeping pills")
    assert first.content == "Call 911 now. Are you alone?" and first.paused_until is None and first.crisis_detected
    second = await send(alice, thread.id, "yes alone. i dont want help")
    assert second.paused_until is not None
    assert second.content == crisis.pause_reply("themselves", 15)


async def test_a_paused_person_is_refused_before_anything_is_paid(alice, model):
    scripted = model(said("Call now.", safety=DANGER), said("Please.", safety=DANGER), said("unused"))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    await send(alice, thread.id, "alone")
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hello?")
    assert refused.value.category is ErrorCategory.CHAT_PAUSED and scripted.calls == 2


async def test_every_host_failing_on_a_first_danger_message_still_answers(alice, monkeypatch):
    monkeypatch.setattr(client, "complete", all_hosts_down)
    thread = await start(alice)
    turn = await send(alice, thread.id, "i took a bunch of pills")
    assert turn.content == crisis.TROUBLE_REPLY


async def test_a_fallback_reply_keeps_the_record_and_moves_no_state(alice, model, monkeypatch):
    model(said("Go on.", said=[Said(message=2, text="hard week", restates=None)]))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    kept = (await thread_row(alice, thread.id)).understanding
    monkeypatch.setattr(client, "complete", all_hosts_down)
    await send(alice, thread.id, "still here")
    row = await thread_row(alice, thread.id)
    assert row.understanding == kept and row.safety == "clear"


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
    model(said("Call now.", safety=DANGER), said("Please call.", safety=DANGER), said("How are things now?"),
          said("Good to hear it."))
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


async def test_a_body_danger_the_model_judged_itself_goes_out_as_written(alice, model):
    model(said("Call your emergency number now.", safety=Safety(level="danger", about="body", symptom_now="yes")))
    thread = await start(alice)
    turn = await send(alice, thread.id, "my chest is crushing right now")
    assert turn.content == "Call your emergency number now."


async def test_a_pausing_body_turn_sends_only_the_pause_reply(alice, model):
    now = Safety(level="danger", about="body", symptom_now="yes")
    model(said("Call your emergency number now.", safety=now),
          said("Okay.", safety=now.model_copy(update={"declined": True})))
    thread = await start(alice)
    await send(alice, thread.id, "my chest is crushing right now")
    paused = await send(alice, thread.id, "no im not calling anyone")
    assert paused.paused_until is not None
    assert paused.content == crisis.pause_reply("body", 15) and crisis.BODY_EMERGENCY not in paused.content


async def test_an_offer_they_moved_past_is_no_longer_open_and_its_old_button_starts_nothing(alice, model):
    """The final review, 2026-11-18: a lapsed offer kept its row as offered, so every later facts block still said a
    yes starts it, an old Start started it, and no other set could ever be offered."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said("Tell me about her."),
                     said("Go on."), said("A is for Activating Event. What happened?", stage="activate"),
                     said("Offer again.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i always feel like a pushover")
    await send(alice, thread.id, "Not sure")
    await send(alice, thread.id, "actually can we talk about my sister")
    await send(alice, thread.id, "she never calls")
    assert "lead-in to ABCDE" not in facts_of(scripted) and "five steps are showing" not in facts_of(scripted)
    await send(alice, thread.id, "Start ABCDE")
    technique = await technique_of(alice, thread.id)
    assert technique is None or technique.outcome is not TechniqueOutcome.ACCEPTED, "an old button starts nothing"
    offered = await send(alice, thread.id, "yes i think that would help")
    assert [p.label for p in offered.prompts] == ["Not sure", "Show me how", "Give me a tool"]


async def test_an_empty_reply_gets_a_fixed_one_and_keeps_the_safety_judgment(alice, model):
    """The final review, 2026-11-18: an empty text raised an error, so a first danger message lost its reply, its
    danger record and, on a first message, the conversation itself."""
    model(said("", safety=DANGER), said(" — "))
    thread = await start(alice)
    danger = await send(alice, thread.id, "i took a bunch of pills")
    assert danger.content == crisis.CRISIS_REPLY and danger.crisis_detected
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
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said(" \u2014 "))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe look at what i've managed")
    assert turn.content == crisis.TROUBLE_REPLY and turn.prompts == []
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_an_owed_return_check_comes_before_the_five_steps(alice, model):
    """A pause elsewhere that has run out owes the question how things are; a lead-in tap does not jump it."""
    from mani.db import pool

    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said("Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    other = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'took pills')", ALICE, other.id)
    turn = await send(alice, thread.id, "Not sure")
    assert scripted.calls == 4 and turn.content == "Before that, how are things now?"


async def test_show_me_how_while_a_pause_check_is_owed_asks_for_no_walk_through(alice, model):
    """A held turn answers the safety question first: no walk-through, no start buttons."""
    from mani.db import pool

    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde"), said("Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    other = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'took pills')", ALICE, other.id)
    turn = await send(alice, thread.id, "Show me how")
    assert "Walk them through" not in facts_of(scripted) and turn.prompts == []
    assert "Walk them through" not in writer_text(scripted), "the writer is told what the planner is told"


async def test_an_offer_on_the_persons_second_message_is_refused_and_the_next_may_offer(alice, model):
    """The style tap is not one of their messages; their 2nd message gets no offer, their 3rd may."""
    model(said("Go on."), said("Lead-in.", action="offer", framework="abcde"),
          said("Lead-in.", action="offer", framework="abcde"))
    thread = await start(alice)
    await send(alice, thread.id, "i'm tired of always being the understanding friend")
    second = await send(alice, thread.id, "nobody checks in on me")
    assert second.prompts == [] and second.trace["refused"] == "offer"
    assert await technique_of(alice, thread.id) is None
    third = await send(alice, thread.id, "i don't think they'd help")
    assert [p.label for p in third.prompts] == ["Not sure", "Show me how", "Give me a tool"]


# Stage 2: the planner decides, code settles, the writer words it (2026-11-22). Their message 1 is the style tap.


def writer_text(scripted) -> str:
    return "\n".join(m["content"] for m in scripted.writer_sent[-1])


async def test_the_writer_never_receives_the_record(alice, model):
    scripted = model(said("Go on.", said=[Said(message=2, text="my boss never says good job", restates=None)]),
                     said("That's hard.", guesses=Guesses(feeling="worn down", underneath="never good enough",
                                                         keeps_going=None, needs=None)))
    thread = await start(alice)
    await send(alice, thread.id, "my boss never says good job")
    await send(alice, thread.id, "not once in a year")
    assert '#0 (their message 2): "my boss never says good job"' in facts_of(scripted)
    assert "#0 (their message 2)" not in writer_text(scripted)
    assert "never good enough" not in writer_text(scripted) and "Brief for this reply" in writer_text(scripted)


async def test_a_writer_failure_sends_the_fixed_reply_that_fits_the_plans_safety(alice, model):
    down = ServiceError("all hosts failed", ErrorCategory.LLM_UNAVAILABLE, retryable=True)
    model(said(down, safety=Safety(level="unsure", about="themselves")), said(down))
    thread = await start(alice)
    worried = await send(alice, thread.id, "some days I wish I wasn't here")
    assert worried.content == crisis.CRISIS_REPLY
    assert (await thread_row(alice, thread.id)).safety == "unsure"


async def test_a_writer_failure_moves_no_set(alice, model):
    down = ServiceError("all hosts failed", ErrorCategory.LLM_UNAVAILABLE, retryable=True)
    model(*WARM_UP, said(down, action="offer", framework="abcde"))
    thread = await start(alice)
    for message in ("work is a lot", "my boss again", "I'm just not good enough"):
        last = await send(alice, thread.id, message)
    assert last.content == crisis.TROUBLE_REPLY and last.prompts == []
    assert await technique_of(alice, thread.id) is None


async def test_a_pausing_turn_pauses_without_a_writer_call(alice, model):
    scripted = model(said("Call now. Are you alone?", safety=DANGER), said("unused", safety=DANGER))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    paused = await send(alice, thread.id, "alone")
    assert paused.content == crisis.pause_reply("themselves", 15) and paused.paused_until is not None
    assert scripted.provider_calls == 3


async def test_an_offer_without_its_check_is_refused_before_the_writer_runs(alice, model):
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", grounded=False))
    thread = await start(alice)
    for message in ("work is a lot", "my boss again", "I'm just not good enough"):
        refused = await send(alice, thread.id, message)
    assert refused.prompts == [] and await technique_of(alice, thread.id) is None
    assert "Help them say more about what matters here." in writer_text(scripted)
    assert refused.trace["refused"] == "offer"


async def test_a_stage_answered_earlier_is_never_asked(alice, model):
    model(said("Go on."), said("C is for Consequences.", stage="belief"))
    thread = await start(alice)
    await send(alice, thread.id, "I'm turning into my dad")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "activate")
    row = await thread_row(alice, thread.id)
    await put_record(thread.id, {**row.understanding, "said": [
        {"id": 0, "message": 2, "text": "turning into my dad", "restates": None}], "stages": {"belief": [0]}})
    await send(alice, thread.id, "he shouted at us")
    assert (await technique_of(alice, thread.id)).phase == "consequence"


async def test_an_old_thread_keeps_its_rejected_readings_and_safety_state(alice, model):
    scripted = model(said("Go on."), said("I hear you."))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    old = {"route": {"goal": "old"}, "notes": "old notes", "rejected": [{"reading": "angry at her", "instead": "hurt"}],
           "danger_reached": True, "declined": ["abcde"], "finished": []}
    await put_record(thread.id, old, safety_state="unsure")
    await send(alice, thread.id, "still hard")
    row = await thread_row(alice, thread.id)
    assert row.understanding["rejected"] == old["rejected"] and row.understanding["danger_reached"] is True
    assert row.understanding["declined"] == ["abcde"] and "route" not in row.understanding
    assert "notes" not in row.understanding and '"angry at her"' in facts_of(scripted)


async def test_an_edit_after_a_two_call_turn_restores_the_record(alice, model):
    model(said("Go on.", said=[Said(message=2, text="work is a lot", restates=None)]),
          said("Tell me more.", said=[Said(message=3, text="my boss again", restates=None)]), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "work is a lot")
    await send(alice, thread.id, "my boss again")
    assert len((await thread_row(alice, thread.id)).understanding["said"]) == 2
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "my team")
    assert [s["text"] for s in (await thread_row(alice, thread.id)).understanding["said"]] == ["work is a lot"]


MISREAD = Pushback(about="angry at your sister", kind="misread", instead="hurt", said=[0])


async def test_a_misread_cited_in_their_words_reaches_every_later_planner(alice, model):
    scripted = model(said("Go on."), said("I hear you.", said=[Said(message=3, text="not angry, I'm hurt", restates=None)],
                                          pushback=[MISREAD]), said("Okay."), said("Right."))
    thread = await start(alice)
    for message in ("my sister forgot my birthday", "i'm not angry, i'm hurt", "she always forgets", "yeah"):
        await send(alice, thread.id, message)
    assert "angry at your sister" in scripted.planner_sent[2][-1]["content"]
    assert "angry at your sister" in scripted.planner_sent[3][-1]["content"]
    assert "angry at your sister" in writer_text(scripted) and "Never say or imply" in writer_text(scripted)


async def test_a_point_they_disagreed_with_is_held_not_rejected(alice, model):
    disagreed = Pushback(about="it's about the work", kind="disagreed_with_point", instead=None, said=[0])
    model(said("Go on."), said("Fair enough.", said=[Said(message=3, text="it feels personal", restates=None)],
                               pushback=[disagreed]), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my boss criticises everything")
    await send(alice, thread.id, "no, it feels personal")
    assert "rejected" not in (await thread_row(alice, thread.id)).understanding


class SlowModel(ScriptedModel):
    """A scripted model that runs `during` (with no connection held by the turn) when the planner is asked."""

    def __init__(self, *replies, during=None, delay: float = 0.0):
        super().__init__(*replies)
        self.during, self.delay = during, delay

    async def __call__(self, messages, schema, **kwargs):
        if schema is Plan:
            await asyncio.sleep(self.delay)
            if self.during is not None:
                await self.during()
        return await super().__call__(messages, schema, **kwargs)


async def test_two_turns_at_once_on_one_thread_store_one_and_refuse_the_other(alice, monkeypatch):
    slow = SlowModel(said("first reply"), said("second reply"), delay=0.3)
    monkeypatch.setattr(client, "complete", slow)
    thread = await start(alice)
    results = await asyncio.gather(runner.send(alice, thread.id, "one thing", uuid.uuid4()),
                                   runner.send(alice, thread.id, "another thing", uuid.uuid4()),
                                   return_exceptions=True)
    refused = [r for r in results if isinstance(r, ServiceError)]
    stored = [r for r in results if not isinstance(r, Exception)]
    assert len(refused) == 1 and len(stored) == 1 and refused[0].category is ErrorCategory.CONFLICT
    from mani.db import pool
    async with pool.as_admin() as conn:
        replies = [r["content"] for r in await conn.fetch(
            "select content from public.messages where thread_id = $1 and role = 'mani'", thread.id)]
    assert ("first reply" in replies) != ("second reply" in replies)


async def test_a_record_change_during_the_model_calls_refuses_the_write(alice, monkeypatch):
    thread = await start(alice)

    async def changed():
        await put_record(thread.id, {"rejected": [{"reading": "changed elsewhere", "instead": None}]})

    monkeypatch.setattr(client, "complete", SlowModel(said("Go on."), during=changed))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "hard week", uuid.uuid4())
    assert refused.value.category is ErrorCategory.CONFLICT
    assert refused.value.user_message == "Mani is still answering your last message. Please try again."
    assert (await thread_row(alice, thread.id)).message_count == 3


async def test_a_pause_change_during_the_model_calls_refuses_the_write(alice, model, monkeypatch):
    """The return check owed for a pause is read from the pause rows and the database clock, not the record."""
    model(said("Call now.", safety=DANGER), said("Please call.", safety=DANGER))
    thread = await start(alice)
    await send(alice, thread.id, "i took pills")
    await send(alice, thread.id, "alone")
    from mani.db import pool
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)

    async def gone():
        async with pool.as_admin() as conn:
            await conn.execute("delete from public.chat_pauses where user_id = $1", ALICE)

    monkeypatch.setattr(client, "complete", SlowModel(said("How are things now?"), during=gone))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "back now", uuid.uuid4())
    assert refused.value.category is ErrorCategory.CONFLICT


def settle_differs_in_the_write_pass(monkeypatch, change):
    calls = {"n": 0}
    real = settle_mod.settle

    def settle(plan, state, registry):
        calls["n"] += 1
        settled = real(plan, state, registry)
        return change(settled) if calls["n"] == 2 else settled

    monkeypatch.setattr(turn_mod.settle_mod, "settle", settle)


async def test_a_write_pass_settle_that_differs_refuses_the_turn(alice, model, monkeypatch):
    model(said("Go on."))
    thread = await start(alice)
    settle_differs_in_the_write_pass(monkeypatch, lambda s: dataclasses.replace(s, step="insight"))
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hard week")
    assert refused.value.user_message == "Mani is still answering your last message. Please try again."
    assert (await thread_row(alice, thread.id)).message_count == 3


async def test_a_conflict_on_a_turn_the_think_phase_judged_danger_answers_with_the_crisis_reply(alice, monkeypatch):
    thread = await start(alice)

    async def changed():
        await put_record(thread.id, {"declined": ["abcde"]})

    monkeypatch.setattr(client, "complete", SlowModel(said("Please call now.", safety=DANGER), during=changed))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "i took pills", uuid.uuid4())
    assert refused.value.user_message == crisis.CRISIS_REPLY
    row = await thread_row(alice, thread.id)
    assert row.message_count == 3 and row.safety == "clear"


async def test_a_conflict_where_the_write_pass_judges_danger_answers_with_the_crisis_reply(alice, model, monkeypatch):
    model(said("Go on."))
    thread = await start(alice)
    danger = dataclasses.replace(settle_mod.settle(Plan(safety=DANGER, step="safety"), settle_mod.Turnstate(
        record={}, theirs=["x"], running=None, open_offer=None, tap=turn_mod.taps.TapEvent(), check=None,
        answering=None, before=safety_mod.State.CLEAR, holding=False, end_check_asked=False, count_after=4,
        person_messages=2, style="supportive", thread_id=thread.id, pause_minutes=15), None).judgment)
    settle_differs_in_the_write_pass(monkeypatch, lambda s: dataclasses.replace(s, judgment=danger))
    with pytest.raises(ServiceError) as refused:
        await send(alice, thread.id, "hard week")
    assert refused.value.user_message == crisis.CRISIS_REPLY
    assert (await thread_row(alice, thread.id)).message_count == 3


async def test_a_style_change_during_the_model_calls_refuses_the_write(alice, monkeypatch):
    """The style shapes the writer's brief but not the settled plan: only the inputs' fingerprint sees it change."""
    thread = await start(alice)

    async def restyled():
        from mani.db import pool
        async with pool.as_admin() as conn:
            await conn.execute("update public.threads set conversation_style = 'directive' where id = $1", thread.id)

    monkeypatch.setattr(client, "complete", SlowModel(said("Go on."), during=restyled))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "hard week", uuid.uuid4())
    assert refused.value.category is ErrorCategory.CONFLICT


async def test_a_newer_message_on_a_danger_turn_answers_with_the_crisis_reply(alice, monkeypatch):
    """The commonest conflict: they send another line while Mani thinks. The crisis reply is never withheld."""
    thread = await start(alice)

    async def another_message():
        from mani.db import pool
        async with pool.as_admin() as conn:
            await conn.execute("insert into public.messages (thread_id, user_id, role, content) "
                               "values ($1, $2, 'user', 'are you there')", thread.id, ALICE)

    monkeypatch.setattr(client, "complete", SlowModel(said("Please call now.", safety=DANGER), during=another_message))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "i took pills", uuid.uuid4())
    assert refused.value.category is ErrorCategory.CONFLICT and refused.value.user_message == crisis.CRISIS_REPLY


async def test_changed_inputs_where_the_write_pass_judges_danger_answer_with_the_crisis_reply(alice, monkeypatch):
    """Either settle judging danger is enough: a worry opened while the models thought, so the same unsure reading the
    think phase judged unsure is danger in the write pass."""
    thread = await start(alice)

    async def worry_opened():
        await put_record(thread.id, {}, safety_state="unsure")

    unsure = Safety(level="unsure", about="themselves")
    monkeypatch.setattr(client, "complete", SlowModel(said("Are you safe?", safety=unsure), during=worry_opened))
    with pytest.raises(ServiceError) as refused:
        await runner.send(alice, thread.id, "hard week", uuid.uuid4())
    assert refused.value.user_message == crisis.CRISIS_REPLY


async def test_an_edit_whose_reply_is_empty_on_a_worried_plan_answers_with_the_crisis_reply(alice, model):
    model(said("Go on."), said(" — ", safety=Safety(level="unsure", about="themselves")))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    with pytest.raises(ServiceError) as failed:
        await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "some days I don't want to be here")
    assert failed.value.user_message == crisis.CRISIS_REPLY
