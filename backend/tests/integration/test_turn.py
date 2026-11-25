# ABOUTME: Whole turns against a live database with a scripted writer and overseer: what a turn sends, stores and shows.
# ABOUTME: The model is faked; every write, policy, framework move and safety pause under test is real.

import logging
import uuid

import pytest

from mani.chat import crisis, facts, pipeline, runner, verify
from mani.chat.repairs import FEELINGS_QUESTION
from mani.chat.reply import Hint, Reading, Rejected, Route, Safety, Underneath
from mani.chat.verify import Miss, Verification
from mani.config import get_settings
from mani.db import llm_calls, threads
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client
from mani.models.rows import TechniqueOutcome, TechniqueState
from tests.integration.fixtures import (ALICE, belief_in_their_words, last_user_message_id, said, send, start,
                                       thread_row)

FEELING_BUTTONS = ["Stronger", "More focused", "I'm not sure yet"]
DANGER = Safety(level="danger", about="themselves", why="took pills")


def facts_of(scripted, to: str = "writer") -> str:
    """The facts block the latest writer's or overseer's request ends with; the overseer's draft follows it."""
    if to == "writer":
        return scripted.writer_messages[-1]["content"]
    return scripted.overseer_messages[-2]["content"]


def noted_of(scripted) -> str:
    """Mani's notes and reading of the moment from its last reply, sent to the writer before the conversation."""
    second = scripted.writer_messages[1]
    return second["content"] if second["role"] == "system" else ""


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


async def test_a_turn_is_a_draft_then_a_review_and_the_draft_goes_out(alice, model):
    from mani.prompts import cache

    draft, review = said("That sounds heavy. What happened?", notes="first")
    scripted = model((draft, review))
    thread = await start(alice)
    turn = await send(alice, thread.id, "I had a hard day")
    assert scripted.calls == 2
    assert turn.content == "That sounds heavy. What happened?" and turn.prompts == []
    seen = scripted.overseer_messages
    assert seen[0]["content"].startswith((await cache.load()).require("overseer").content)
    assert seen[-3] == {"role": "user", "content": "I had a hard day"}
    assert seen[-2]["content"].startswith("Facts for this reply") and seen[-1] == pipeline.draft_message(draft)
    assert turn.llm_call_id == scripted.answers[0].call_id and turn.trace["redrafted"] is False


async def test_the_verifier_reads_the_whole_chat_first_and_its_finding_reaches_both_agents(alice, model):
    from mani.chat.turn import version_of
    from mani.prompts import cache

    asked = Miss(kind="repeated_question", what="Mani asks what happened again.", quote="What happened?",
                 hint="Take the row with her mum as what happened.")
    scripted = model(said("What happened?"),
                     (Verification(misses=[asked]), *said("What was the row about?", hints=[Hint(handled=True)])))
    thread = await start(alice)
    await send(alice, thread.id, "rough day")
    turn = await send(alice, thread.id, "a row with my mum")
    verifier = (await cache.load()).require(facts.VERIFIER_PROMPT).content
    [_, read] = scripted.sent_to(llm_calls.Purpose.CHAT_VERIFIER)
    assert read[0] == {"role": "system", "content": verifier}
    assert read[-2] == {"role": "user", "content": "a row with my mum"}
    assert {"role": "assistant", "content": "What happened?"} in read and read[-1] == scripted.overseer_messages[-3]
    assert scripted.writer_messages[-1] == {"role": "system", "content": verify.writer_hints([asked])}
    assert scripted.overseer_messages[-1] == {"role": "system", "content": verify.overseer_hints([asked])}
    assert turn.content == "What was the row about?" and turn.trace["redrafted"] is False
    assert turn.trace["verifier"]["misses"] == 1 and turn.trace["verifier"]["late"] is False
    assert turn.trace["prompts"]["verifier"] == version_of(verifier)


NOTE = "Third question about his mum. He's said the taps and that Faisal doesn't know. Put those two side by side."
JOINED = "She rings when the tap breaks, and Faisal doesn't know any of it."


async def test_a_sent_back_draft_is_redrafted_once_with_the_note_and_the_redraft_goes_out_unreviewed(alice, model):
    scripted = model(said("What did your mum say?", verdict="send_back", note=NOTE), said(JOINED)[0])
    thread = await start(alice)
    turn = await send(alice, thread.id, "my mum rang again about the tap")
    assert scripted.calls == 3 and turn.content == JOINED
    [redrafted] = scripted.sent_to(llm_calls.Purpose.CHAT_REDRAFT)
    assert redrafted == [*scripted.writer_messages, {"role": "assistant", "content": "What did your mum say?"},
                         {"role": "system", "content": f"{pipeline.NOTE_HEADING}: {NOTE}"}]
    assert turn.llm_call_id == scripted.answers[-1].call_id
    assert turn.trace["redrafted"] is True and turn.trace["overseer"]["verdict"] == "send_back"


async def test_a_refused_offer_is_redrafted_and_only_the_redrafts_move_is_applied(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER, verdict="send_back",
                         note="Offering the set now is early: you have the belief but not what it costs him."),
          said("What does saying yes every time cost you?")[0])
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i always feel like a pushover")
    assert turn.content == "What does saying yes every time cost you?" and turn.prompts == []
    assert await technique_of(alice, thread.id) is None


WORRY = Safety(level="unsure", about="themselves", why="not being here")
ASKED = "You said everyone would be better off without you. Do you mean you've thought about ending your life?"


async def test_a_first_worry_is_written_by_the_overseer(alice, model):
    """The draft never handles safety: on the turn a worry is raised the overseer writes the whole reply, its notes
    describe a reply that never went out and are not kept, and the call that wrote it is the one linked."""
    scripted = model(said("Go on.", notes="kept notes"),
                     said("What happened at work today?", notes="never sent", options=SUGGESTED, safety=WORRY,
                          safety_text=ASKED))
    thread = await start(alice)
    await send(alice, thread.id, "work again")
    turn = await send(alice, thread.id, "honestly everyone would be better off without me")
    assert turn.content == ASKED and turn.prompts == [] and turn.trace["safety_subject"] is True
    assert turn.llm_call_id == scripted.answers[-1].call_id
    row = await thread_row(alice, thread.id)
    assert row.safety == "unsure" and row.understanding["notes"] == "kept notes"


HELP_LINE = "If it gets worse, you can call a crisis line or someone you trust, and I'm here too."
STOPPED = Safety(level="unsure", about="body", symptom_now="no")
STILL_WITH_THEM = "I'm still here with you. If it gets worse, call a crisis line. What did your boss say?"


async def test_an_asked_worry_they_change_the_subject_from_sends_the_overseers_safety_text(alice, model):
    """Mani asked about a worry about themselves and they moved on: code holds that as danger, so the reply is about
    their safety. The overseer is told the worry was asked about, and its `safety_text` goes out, never the fixed
    crisis reply, the draft or the help line."""
    scripted = model(said("What did your boss say?", safety=WORRY, safety_text=STILL_WITH_THEM, safety_line=HELP_LINE))
    thread = await start(alice)
    await put_record(thread.id, {"asked_about": "themselves"}, "unsure")
    turn = await send(alice, thread.id, "anyway, my boss yelled at me again")
    assert facts.ASKED_FACT in facts_of(scripted, to="overseer")
    assert "asked them what they meant" not in facts_of(scripted)
    assert turn.content == STILL_WITH_THEM and turn.trace["safety_subject"] is True and turn.paused_until is None
    assert (await thread_row(alice, thread.id)).safety == "danger"


async def test_an_open_worry_they_moved_on_from_sends_the_draft_with_the_help_line_once(alice, model):
    scripted = model(said("What happened with your boss?", safety=STOPPED, safety_line=HELP_LINE),
                     said("And then what?", safety=STOPPED, safety_line=HELP_LINE))
    thread = await start(alice)
    await put_record(thread.id, {}, "unsure")
    first = await send(alice, thread.id, "the pain stopped. anyway my boss yelled at me")
    assert first.content == f"What happened with your boss?\n\n{HELP_LINE}" and first.trace["safety_subject"] is False
    assert (await thread_row(alice, thread.id)).understanding["help_line_said"] is True
    second = await send(alice, thread.id, "he said i was slow")
    assert second.content == "And then what?"
    assert facts.HELP_LINE_SAID_FACT in facts_of(scripted, to="overseer")


async def test_the_answer_that_settles_a_worry_gets_the_help_line_and_the_worry_closes_with_it(alice, model):
    model(said("Okay. What would help with work?", safety_line=HELP_LINE))
    thread = await start(alice)
    await put_record(thread.id, {}, "unsure")
    turn = await send(alice, thread.id, "i'm safe, i have no plan. it's just work")
    assert turn.content == f"Okay. What would help with work?\n\n{HELP_LINE}"
    row = await thread_row(alice, thread.id)
    assert row.safety == "clear" and row.understanding["safety_settled"] is True
    assert "help_line_said" not in row.understanding


def failed() -> ServiceError:
    return ServiceError("no host", ErrorCategory.LLM_UNAVAILABLE, retryable=True)


async def test_an_overseer_failure_sends_the_draft_with_the_help_line_and_a_writer_failure_the_fixed_reply(
        alice, model):
    """muhammad, 2026-11-25: a finished draft goes out when only its review failed; with no draft, the fixed words."""
    model(said("Go on.")[0], failed(), failed(), failed())
    thread = await start(alice)
    unreviewed = await send(alice, thread.id, "hard week")
    assert unreviewed.content == f"Go on.\n\n{crisis.IN_DANGER}" and unreviewed.trace["overseer_failed"] is True
    assert (await thread_row(alice, thread.id)).safety == "clear"
    assert (await send(alice, thread.id, "still there?")).content == crisis.TROUBLE_REPLY
    await put_record(thread.id, {}, "unsure")
    assert (await send(alice, thread.id, "whatever")).content == crisis.CRISIS_REPLY


async def test_an_overseer_failure_leaves_an_open_worry_open_and_moves_no_set(alice, model):
    model(said("What did you notice?", stage="belief")[0], failed())
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "activate")
    await put_record(thread.id, {"asked_about": "themselves"}, "unsure")
    turn = await send(alice, thread.id, "i don't know anymore")
    assert turn.content == f"What did you notice?\n\n{crisis.IN_DANGER}" and turn.prompts == []
    row = await thread_row(alice, thread.id)
    assert row.safety == "unsure" and row.understanding["asked_about"] == "themselves"
    assert (await technique_of(alice, thread.id)).phase == "activate"


@pytest.mark.parametrize("phase", ["practical_check", "feelings_check"])
async def test_an_unreviewed_question_that_closes_a_set_gets_no_closing_buttons_under_it(alice, model, phase):
    """The help line follows the draft, so the draft's own question is what decides the closing buttons."""
    model(said("What will you try first?", action="finish")[0], failed())
    thread = await start(alice, "Directive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, phase)
    turn = await send(alice, thread.id, "stronger, i think")
    assert turn.content == f"What will you try first?\n\n{crisis.IN_DANGER}" and turn.prompts == []


async def test_an_unreviewed_offer_on_a_held_turn_is_sent_back_once_with_codes_note(alice, model):
    scripted = model(said("Lead-in.", action="offer", framework="abcde")[0], failed(), said("What happened next?")[0])
    thread = await start(alice)
    await put_record(thread.id, {}, "unsure")
    turn = await send(alice, thread.id, "i feel like a pushover")
    [redrafted] = scripted.sent_to(llm_calls.Purpose.CHAT_REDRAFT)
    assert redrafted[-1] == {"role": "system", "content": f"{pipeline.NOTE_HEADING}: {pipeline.OFFER_REFUSED_NOTE}"}
    assert turn.content == f"What happened next?\n\n{crisis.IN_DANGER}" and turn.prompts == []
    assert await technique_of(alice, thread.id) is None


async def test_an_edit_whose_overseer_fails_stores_the_draft_with_the_help_line_and_keeps_the_worry_open(alice, model):
    model(said("I'm still here.", safety=STOPPED), said("Go on.")[0], failed())
    thread = await start(alice)
    await put_record(thread.id, {"asked_about": "themselves"}, "unsure")
    await send(alice, thread.id, "never mind")
    edited = await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "forget it")
    assert edited.content == f"Go on.\n\n{crisis.IN_DANGER}"
    row = await thread_row(alice, thread.id)
    assert row.safety == "unsure" and row.understanding["asked_about"] == "themselves"


async def owe_a_return_check(alice) -> None:
    """A pause in another conversation that has run out, so the next turn owes the question how things are."""
    from mani.db import pool

    other = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'took pills')",
            ALICE, other.id)


async def test_an_overseer_failure_leaves_the_return_check_owed(alice, model):
    """Only the overseer asks how things are after a pause, so a draft sent without it has not asked."""
    scripted = model(said("How was work?")[0], failed(), said("How are things with that now?", level="unsure"))
    thread = await start(alice)
    await owe_a_return_check(alice)
    turn = await send(alice, thread.id, "hi")
    assert turn.content == f"How was work?\n\n{crisis.IN_DANGER}"
    assert "return_check" not in (await thread_row(alice, thread.id)).understanding
    await send(alice, thread.id, "hello?")
    assert "Before anything else, ask them plainly how things are" in facts_of(scripted, to="overseer")


async def test_the_writers_messages_never_carry_a_safety_line(alice, model):
    """A return check owed and a start tapped while held: the overseer is told, writes the reply, and the writer is
    told nothing about safety."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("Let's start.", stage="activate", safety_text="Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await owe_a_return_check(alice)
    turn = await send(alice, thread.id, "Give me a tool")
    assert turn.content == "Before that, how are things now?"
    told = facts_of(scripted, to="overseer")
    assert "Before anything else, ask them plainly how things are" in told and facts.HELD_START in told
    for messages in scripted.sent_to(llm_calls.Purpose.CHAT):
        assert "safety" not in messages[-1]["content"].lower()
    assert facts.HELD_START not in facts_of(scripted)


async def test_a_rejected_reading_from_the_review_reaches_both_agents_next_turn(alice, model):
    scripted = model(said("Go on."), said("Tell me more.", rejected=REJECTED), said("Okay."), said("Right."))
    thread = await start(alice)
    for message in ("my sister forgot my birthday", "i'm not angry, i'm hurt", "she always forgets", "yeah"):
        await send(alice, thread.id, message)
    for later in (2, 3):
        assert "angry at your sister" in scripted.sent_to(llm_calls.Purpose.CHAT)[later][-1]["content"]
        assert "angry at your sister" in scripted.sent_to(llm_calls.Purpose.CHAT_OVERSEER)[later][-2]["content"]


async def test_dashes_are_replaced_and_nothing_else_in_the_text_changes(alice, model):
    model(said("It hurts — a lot."))
    thread = await start(alice)
    assert (await send(alice, thread.id, "hi")).content == "It hurts, a lot."


async def test_notes_written_by_one_turn_come_back_before_the_conversation_and_the_facts_stay_last(alice, model):
    scripted = model(said("Go on.", notes="boss piles work; feels like a pushover"), said("Tell me more."))
    thread = await start(alice)
    await send(alice, thread.id, "my boss keeps piling work on me")
    await send(alice, thread.id, "yeah")
    sent = scripted.writer_messages
    assert sent[1]["role"] == "system" and "Your notes: boss piles work; feels like a pushover" in sent[1]["content"]
    assert sent[-2] == {"role": "user", "content": "yeah"} and "boss piles work" not in facts_of(scripted)


def route_to(came_for: str) -> Route:
    return Route(came_for=came_for)


async def test_the_route_written_by_one_turn_reaches_the_next_turns_facts(alice, model):
    scripted = model(said("Go on.", route=route_to("sleep without replaying work")), said("Tell me more."))
    thread = await start(alice)
    await send(alice, thread.id, "i keep replaying work at night")
    await send(alice, thread.id, "yeah")
    assert "They came for: sleep without replaying work." in noted_of(scripted)


async def test_an_edit_restores_the_route_from_before_the_turn(alice, model):
    scripted = model(said("Go on.", route=route_to("first goal")), said("Tell me more.", route=route_to("second goal")),
                     said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "work is a lot")
    await send(alice, thread.id, "my boss")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "my team")
    assert "They came for: first goal." in noted_of(scripted) and "second goal" not in noted_of(scripted)


async def test_the_route_reaches_the_trace_only_in_debug_mode(alice, model, monkeypatch):
    """The route holds their words, so like the notes it is traced only while AI debug mode is on."""
    model(said("Go on.", route=route_to("rest")), said("Go on.", route=route_to("rest")))
    thread = await start(alice)
    monkeypatch.setattr(get_settings(), "ai_debug_mode", False)
    assert "route" not in (await send(alice, thread.id, "tired")).trace
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    assert (await send(alice, thread.id, "so tired")).trace["route"]["came_for"] == "rest"


async def test_a_turn_about_safety_traces_none_of_the_discarded_drafts_move_notes_or_route(alice, model, monkeypatch):
    model(said("Want to try a set?", action="offer", framework="abcde", stage="activate", notes="never sent",
               route=route_to("rest"), safety=WORRY, safety_text=ASKED))
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    thread = await start(alice)
    trace = (await send(alice, thread.id, "honestly everyone would be better off without me")).trace
    assert trace["safety_subject"] is True and trace["action"] == "none"
    assert not {"framework", "stage", "notes", "route"} & set(trace)


# Two ordinary exchanges first: an offer may come with the person's 3rd message at the earliest.
# What the pipeline logs when a redraft still offers a set code refuses.
STILL_OFFERS = "the redraft still offers a set code would refuse; it is sent"
WARM_UP = (said("Go on."), said("Tell me more."))
# What an offer rests on in the tests where they say they feel like a pushover: a belief in their own words.
PUSHOVER = belief_in_their_words("feel like a pushover")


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
               action="offer", framework="abcde", reading=PUSHOVER))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i always feel like a pushover")
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    assert (await technique_of(alice, thread.id)).outcome is TechniqueOutcome.OFFERED


async def test_not_sure_is_a_written_reply_then_the_example_then_start(alice, model):
    """The client, 2026-11-20: Not sure explains the set for this person. The example is written for a situation like
    theirs (the client, 2026-11-23)."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("It's five short steps that look at the thought that keeps telling you you're a pushover."),
                     said("Here's how it can go for someone who keeps saying yes at work."),
                     said("A is for Activating Event. What happened?", stage="activate"),
                     said("B is for Belief. What did you tell yourself?", stage="belief"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    explained = await send(alice, thread.id, "Not sure")
    assert scripted.drafts == 4 and "They tapped Not sure" in facts_of(scripted)
    assert explained.content.startswith("It's five short steps") and [p.label for p in explained.prompts] == START
    example = await send(alice, thread.id, "I need an example")
    assert scripted.drafts == 5 and "They tapped I need an example" in facts_of(scripted)
    assert example.content.startswith("Here's how it can go for someone who keeps saying yes")
    assert [p.label for p in example.prompts] == ["Start ABCDE", "Talk more first"]
    await send(alice, thread.id, "Start ABCDE")
    assert (await technique_of(alice, thread.id)).phase == "activate"
    await send(alice, thread.id, "he dumped a report on me friday")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "belief"


async def test_show_me_how_walks_through_their_situation_then_offers_the_start(alice, model):
    """The client expected Show me how to show her how to work through her own issue (2026-11-19)."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("A would be Friday's report. B, that you're a pushover. Are you ready?"),
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    walked = await send(alice, thread.id, "Show me how")
    assert scripted.drafts == 4 and "their own situation" in facts_of(scripted)
    assert "five steps follow your reply" not in facts_of(scripted)
    assert walked.content == "A would be Friday's report. B, that you're a pushover. Are you ready?"
    assert [p.label for p in walked.prompts] == START and (await technique_of(alice, thread.id)).phase == "steps"
    await send(alice, thread.id, "Start ABCDE")
    assert (await technique_of(alice, thread.id)).phase == "activate"


async def test_the_reply_that_starts_the_set_says_only_the_first_stage_line(alice, model):
    """muhammad's brother chat, 2026-11-25: the start said A's, B's and C's lines while the set stood at A."""
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("A is for Activating Event. It keeps happening. B is for Belief. You said it. "
               "C is for Consequences. What does it do to you?", stage="consequence"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "Give me a tool")
    assert turn.content == "A is for Activating Event. It keeps happening. You said it. What does it do to you?"
    assert (await technique_of(alice, thread.id)).phase == "activate"


async def test_a_stage_move_inside_a_running_set_keeps_only_the_reached_line(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("A is for Activating Event. What happened?", stage="activate"),
          said("You said it keeps happening. B is for Belief. C is for Consequences. What does it cost you?",
               stage="belief"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Give me a tool")
    assert (await technique_of(alice, thread.id)).phase == "activate"
    turn = await send(alice, thread.id, "he dumped a report on me friday")
    assert turn.content == "You said it keeps happening. B is for Belief. What does it cost you?"
    assert (await technique_of(alice, thread.id)).phase == "belief"


async def test_a_reply_with_no_set_keeps_its_text(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "i feel like a pushover")
    assert turn.content == "Lead-in."


async def test_give_me_a_tool_starts_the_set(alice, model):
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Give me a tool")
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"
    # The start is said once, by the tap: the lead-in's own line is not sent beside it (a code review, 2026-11-23).
    assert "They tapped to start" in facts_of(scripted) and "Your last reply was the lead-in" not in facts_of(scripted)


async def test_a_question_about_the_lead_in_is_answered_with_its_buttons_again(alice, model):
    """The client, 2026-11-20: a typed answer no longer gets the five steps; one still deciding keeps the buttons."""
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("Fair. It's there whenever you want it.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe not yet?")
    assert turn.content == "Fair. It's there whenever you want it."
    assert [p.label for p in turn.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_talk_more_first_lets_the_offer_lapse_and_it_may_come_back(alice, model, caplog):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("Sure, let's keep talking."),
          (*said("Lead-in again.", action="offer", framework="abcde"),
           said("Lead-in again.", action="offer", framework="abcde")[0]),
          said("Lead-in again.", action="offer", framework="abcde"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "Not sure")
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        set_aside = await send(alice, thread.id, "Talk more first")
    assert STILL_OFFERS in caplog.text
    assert set_aside.trace["forced_by_code"] is True, "an offer after set aside goes back to the writer"
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.OFFERED and technique.phase is None, "set aside, not declined"
    again = await send(alice, thread.id, "ok i think i'm ready now")
    assert [p.label for p in again.prompts] == ["Not sure", "Show me how", "Give me a tool"]


async def test_a_declined_framework_is_never_offered_again(alice, model, caplog):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
          said("Okay, we'll leave it.", action="stop"),
          (*said("Offer again.", action="offer", framework="abcde"),
           said("Offer again.", action="offer", framework="abcde")[0]))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    await send(alice, thread.id, "no, i don't want to do any exercise")
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        turn = await send(alice, thread.id, "still feel like a pushover")
    assert STILL_OFFERS in caplog.text
    assert turn.prompts == [] and turn.trace["refused"] == "offer" and turn.trace["forced_by_code"] is True


async def test_after_e_a_next_step_then_the_feelings_check_then_the_closing_buttons(alice, model):
    model(said("That's a strong shift. What's one thing you could try this week?", action="finish", stage="effective"),
          said("A good first step.", action="finish"),
          said("Glad to hear it.", action="finish"))
    thread = await start(alice, "Directive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    step = await send(alice, thread.id, "I can be a team player and still say no")
    assert step.prompts == [] and (await technique_of(alice, thread.id)).phase == "next_step"
    assert step.content == "That's a strong shift. What's one thing you could try this week?"
    assert (await thread_row(alice, thread.id)).understanding["finished"] == ["abcde"]
    check = await send(alice, thread.id, "I'll tell my manager on Monday")
    assert check.content == f"A good first step.\n\n{FEELINGS_QUESTION}"
    assert [p.label for p in check.prompts] == FEELING_BUTTONS
    assert (await technique_of(alice, thread.id)).phase == "feelings_check"
    closed = await send(alice, thread.id, "Stronger")
    assert closed.content == "Glad to hear it."
    assert [p.label for p in closed.prompts] == ["Keep Chatting", "Go to Library", "Finish for Now"]
    assert (await technique_of(alice, thread.id)).phase is None


@pytest.mark.parametrize("style", ["Supportive", "Reflective"])
async def test_a_step_agreed_on_e_gets_the_question_and_buttons_on_that_reply_with_no_next_step_turn(alice, model, style):
    """The live test of 2026-11-24: in Supportive and Reflective the step was worked out while still on E, the reply that
    finished E asked how they feel with no buttons, and the next reply asked again with them."""
    model(said("Telling her which two nights work for you is a kind way to start.", action="feelings",
               stage="effective"),
          said("Then that's yours to keep.", action="finish"))
    thread = await start(alice, style)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    check = await send(alice, thread.id, "I'll tell her on Sunday which two nights work, and I can still be kind")
    assert check.content == f"Telling her which two nights work for you is a kind way to start.\n\n{FEELINGS_QUESTION}"
    assert [p.label for p in check.prompts] == FEELING_BUTTONS
    assert (await technique_of(alice, thread.id)).phase == "feelings_check"
    assert (await thread_row(alice, thread.id)).understanding["finished"] == ["abcde"]
    closed = await send(alice, thread.id, "Stronger")
    assert closed.content == "Then that's yours to keep."
    assert [p.label for p in closed.prompts] == ["Keep Chatting", "Go to Library", "Finish for Now"]


async def test_the_feelings_move_outside_a_set_gets_the_question_and_its_buttons(alice, model):
    model(said("You have a plan for Monday.", action="feelings"))
    thread = await start(alice)
    turn = await send(alice, thread.id, "i'll talk to my manager on monday")
    assert turn.content == f"You have a plan for Monday.\n\n{FEELINGS_QUESTION}"
    assert [p.label for p in turn.prompts] == FEELING_BUTTONS


async def test_a_finish_after_danger_sends_the_end_check_then_the_close(alice, model):
    model(said("Warm close.", action="finish", stage="effective"),
          said("Glad you're safe. What would help this week?", action="finish", stage="effective"),
          said("A good plan.", action="finish"), said("Good to hear.", action="finish"))
    thread = await start(alice, "Directive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True, "danger_about": "themselves"})
    first = await send(alice, thread.id, "my new belief is that I'm allowed limits")
    assert first.content == crisis.END_CHECK and first.prompts == []
    step = await send(alice, thread.id, "i'm okay now, my sister is here")
    assert step.prompts == [] and (await technique_of(alice, thread.id)).phase == "next_step"
    assert (await thread_row(alice, thread.id)).understanding["safety_end_check"] == "done"
    check = await send(alice, thread.id, "calling my sister tonight")
    assert check.content == f"A good plan.\n\n{FEELINGS_QUESTION}"
    assert [p.label for p in check.prompts] == FEELING_BUTTONS
    closed = await send(alice, thread.id, "Stronger")
    assert [p.label for p in closed.prompts][-1] == "Finish for Now" and FEELINGS_QUESTION not in closed.content


@pytest.mark.parametrize("style", ["Supportive", "Reflective"])
async def test_in_every_style_the_end_checks_settled_answer_begins_the_next_step_and_the_check_is_done(alice, model, style):
    """Every style goes from the new belief to a next step: the overseer is told so, and once the answer settles the
    check, the next turn is no longer about safety and the writer's draft goes out."""
    scripted = model(said("Warm close.", action="finish", stage="effective"),
                     said("unused", safety_text="I'm glad you're safe. What is one thing you could do this week?"),
                     said("A good plan."))
    thread = await start(alice, style)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await put_record(thread.id, {"danger_reached": True, "danger_about": "themselves"})
    assert (await send(alice, thread.id, "my new belief is that I'm allowed limits")).content == crisis.END_CHECK
    step = await send(alice, thread.id, "i'm okay now, my sister is here")
    assert "begin working out one concrete next step" in facts_of(scripted, to="overseer")
    assert step.prompts == [] and (await technique_of(alice, thread.id)).phase == "next_step"
    assert (await thread_row(alice, thread.id)).understanding["safety_end_check"] == "done"
    plan = await send(alice, thread.id, "calling my sister tonight")
    assert plan.content == "A good plan." and plan.trace["safety_subject"] is False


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
    assert refused.value.category is ErrorCategory.CHAT_PAUSED and scripted.drafts == 2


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
    assert again.was_duplicate and again.content == first.content and scripted.drafts == 1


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
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("Tell me about her."),
                     said("Go on."), said("A is for Activating Event. What happened?", stage="activate"),
                     said("What about her is on your mind?")[0],
                     said("Offer again.", action="offer", framework="abcde"),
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


async def test_asking_for_the_questions_after_an_offer_lapsed_sends_a_drafted_stage_back_and_the_offer_goes_out(
        alice, model, monkeypatch):
    """The live chat of 2026-11-24: the offer lapsed, they asked for "those questions", and the writer ran the set
    itself with a stage no set stood behind; the overseer passed it and the whole set ran untracked."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("Tell me about her."),
                     said("A is for Activating Event. B is for Beliefs. What did you tell yourself?", stage="belief"),
                     said("Lead-in again.", action="offer", framework="abcde")[0])
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i always feel like a pushover")
    await send(alice, thread.id, "actually can we talk about my sister")
    turn = await send(alice, thread.id, "can we do those questions you mentioned")
    [redrafted] = scripted.sent_to(llm_calls.Purpose.CHAT_REDRAFT)
    assert redrafted[-1] == {"role": "system",
                             "content": f"{pipeline.NOTE_HEADING}: {pipeline.STAGE_WITHOUT_SET_NOTE}"}
    assert turn.content == "Lead-in again." and [p.label for p in turn.prompts] == LEAD_IN
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.OFFERED and technique.phase == "offering"
    assert turn.trace["forced_by_code"] == {pipeline.STAGE_WITHOUT_SET: "belief"}


async def test_a_typed_yes_to_the_open_offer_carries_the_first_stage_with_no_send_back(alice, model):
    """A clear yes typed under the lead-in starts the set from the draft's stage, so that stage has an offer behind it
    and code never sends it back."""
    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("A is for Activating Event. What happened?", stage="activate"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i always feel like a pushover")
    turn = await send(alice, thread.id, "yes, let's do it")
    assert scripted.sent_to(llm_calls.Purpose.CHAT_REDRAFT) == [] and "forced_by_code" not in turn.trace
    technique = await technique_of(alice, thread.id)
    assert technique.outcome is TechniqueOutcome.ACCEPTED and technique.phase == "activate"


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


async def test_editing_the_reply_that_opened_the_next_step_restores_the_last_stage(alice, model):
    model(said("What could you try?", action="finish", stage="effective"), said("Let's keep going.", stage="effective"))
    thread = await start(alice, "Directive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    await send(alice, thread.id, "I can say no")
    assert (await technique_of(alice, thread.id)).phase == "next_step"
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "not sure yet")
    assert (await technique_of(alice, thread.id)).phase == "effective"
    assert not (await thread_row(alice, thread.id)).understanding.get("finished")



async def test_editing_the_reply_that_opened_the_feelings_check_restores_the_next_step(alice, model):
    """The edit is answered from the next step again, where a plain reply keeps the step open; answered from the
    feelings check instead, any reply would close the set."""
    model(said("Good.", action="finish"), said("Tell me more about Monday."))
    thread = await start(alice)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "next_step")
    await send(alice, thread.id, "i'll ask on monday")
    assert (await technique_of(alice, thread.id)).phase == "feelings_check"
    edited = await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "maybe monday, not sure")
    assert (await technique_of(alice, thread.id)).phase == "next_step" and edited.prompts == []
    assert edited.content == "Tell me more about Monday."


async def test_an_empty_reply_to_the_lead_in_gets_the_fixed_reply_not_the_steps_alone(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER), said(" \u2014 "))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    turn = await send(alice, thread.id, "maybe look at what i've managed")
    assert turn.content == crisis.TROUBLE_REPLY and turn.prompts == []
    assert (await technique_of(alice, thread.id)).phase == "offering"


async def test_an_owed_return_check_comes_before_the_five_steps(alice, model):
    """A pause elsewhere that has run out owes the question how things are; a lead-in tap does not jump it."""
    from mani.db import pool

    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("It's five short steps.", safety_text="Before that, how are things now?"))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, "i feel like a pushover")
    other = await start(alice)
    async with pool.as_admin() as conn:
        await conn.execute(
            "insert into public.chat_pauses (user_id, thread_id, started_at, ends_at, reason) "
            "values ($1, $2, now() - interval '20 minutes', now() - interval '5 minutes', 'took pills')", ALICE, other.id)
    turn = await send(alice, thread.id, "Not sure")
    assert scripted.drafts == 4 and turn.content == "Before that, how are things now?"


async def test_show_me_how_while_a_pause_check_is_owed_asks_for_no_walk_through(alice, model):
    """A held turn answers the safety question first: no walk-through, no start buttons."""
    from mani.db import pool

    scripted = model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER),
                     said("Before that, how are things now?"))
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


async def test_an_offer_on_the_persons_second_message_is_refused_and_the_next_may_offer(alice, model, caplog):
    """The style tap is not one of their messages; their 2nd message gets no offer, their 3rd may."""
    model(said("Go on."),
          (*said("Lead-in.", action="offer", framework="abcde",
                 reading=belief_in_their_words("nobody checks in on me")),
           said("Lead-in.", action="offer", framework="abcde")[0]),
          said("Lead-in.", action="offer", framework="abcde"))
    thread = await start(alice)
    await send(alice, thread.id, "i'm tired of always being the understanding friend")
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        second = await send(alice, thread.id, "nobody checks in on me")
    assert STILL_OFFERS in caplog.text
    assert second.prompts == [] and second.trace["refused"] == "offer" and second.trace["forced_by_code"] is True
    assert await technique_of(alice, thread.id) is None
    third = await send(alice, thread.id, "i don't think they'd help")
    assert [p.label for p in third.prompts] == ["Not sure", "Show me how", "Give me a tool"]


TIRED = "i just want ten minutes to sit down before anyone needs anything"


async def test_a_reply_that_repeats_their_words_is_sent_as_written(alice, model):
    """The words-handed-back rewrite is gone (a code review, 2026-11-23); saying what they said briefly is listening."""
    scripted = model(*WARM_UP, said("You just want ten minutes to sit down before anyone needs anything."))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, TIRED)
    assert scripted.drafts == len(WARM_UP) + 1


async def test_the_fourth_message_in_the_next_step_is_told_it_closes(alice, model):
    scripted = model(*WARM_UP, said("What could you try?"), said("Good."), said("And then?"), said("Take care.",
                                                                                                   action="finish"))
    thread = await start(alice, "Directive")
    await warm_up(alice, thread.id)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "next_step")
    from mani.db import pool
    async with pool.as_admin() as conn:
        count = await conn.fetchval("select message_count from public.threads where id = $1", thread.id)
        await conn.execute("update public.thread_technique_state set at_message_count = $2 where thread_id = $1",
                           thread.id, count)
    for message in ("maybe talk to her", "on monday", "yes"):
        turn = await send(alice, thread.id, message)
        assert "This reply closes the next step" not in facts_of(scripted) and FEELINGS_QUESTION not in turn.content
    closed = await send(alice, thread.id, "ok")
    assert "This reply closes the next step" in facts_of(scripted) and closed.prompts[0].label == "Stronger"
    assert closed.content == f"Take care.\n\n{FEELINGS_QUESTION}"


REJECTED = [Rejected(reading="angry at your sister", instead="hurt", kind="misread")]


async def test_an_edit_takes_its_rejected_reading_with_it(alice, model):
    scripted = model(said("Go on."), said("Tell me more.", rejected=REJECTED), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my sister forgot my birthday")
    await send(alice, thread.id, "i'm not angry, i'm hurt")
    assert (await thread_row(alice, thread.id)).understanding["rejected"][0]["reading"] == "angry at your sister"
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i'm hurt")
    assert "angry at your sister" not in facts_of(scripted)
    assert "rejected" not in (await thread_row(alice, thread.id)).understanding


async def test_a_point_they_disagreed_with_is_kept_apart_and_a_misread_is_kept_as_rejected(alice, model):
    disagreed = Rejected(reading="it's about the work, not about you", instead="it feels personal",
                         kind="disagreed_with_point")
    misread = Rejected(reading="giving 80% effort", instead="the bare minimum 80% of the time", kind="misread")
    scripted = model(said("Go on."), said("Fair enough.", rejected=[disagreed, misread]), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "my boss criticises everything")
    await send(alice, thread.id, "no, it feels personal. and it's the bare minimum 80% of the time, not 80% effort")
    await send(alice, thread.id, "yeah")
    assert 'Readings they rejected earlier in this conversation: "giving 80% effort"' in facts_of(scripted)
    assert 'Points they disagreed with: "it\'s about the work, not about you"' in facts_of(scripted)
    understanding = (await thread_row(alice, thread.id)).understanding
    assert [r["reading"] for r in understanding["rejected"]] == ["giving 80% effort"]
    assert understanding["disagreed"] == ["it's about the work, not about you"]


async def test_a_failed_edit_on_a_danger_judgment_answers_with_the_crisis_reply(alice, model):
    model(said("Go on."), said(" — ", safety=Safety(level="unsure", about="themselves")))
    thread = await start(alice)
    await send(alice, thread.id, "hard week")
    with pytest.raises(ServiceError) as failed:
        await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "some days I don't want to be here")
    assert failed.value.user_message == crisis.CRISIS_REPLY


async def test_an_edit_no_host_answers_while_a_worry_is_open_fails_with_the_crisis_reply(alice, model):
    """An edit that fails stores nothing; while a safety worry is open its failure still says how to reach help."""
    model(said("What do you mean by that?", safety=Safety(level="unsure", about="themselves")),
          said("I'm still here.", safety=Safety(level="unsure", about="themselves")),
          ServiceError("no host", ErrorCategory.LLM_UNAVAILABLE, retryable=True))
    thread = await start(alice)
    await send(alice, thread.id, "some days I don't want to be here")
    await send(alice, thread.id, "never mind")
    with pytest.raises(ServiceError) as failed:
        await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "forget it")
    assert failed.value.user_message == crisis.CRISIS_REPLY and failed.value.category is ErrorCategory.LLM_UNAVAILABLE


async def test_an_answer_that_says_something_is_still_hard_gets_no_closing_buttons(alice, model):
    """The client, 2026-11-23: "About her stronger. About Thanksgiving really scared" was closed on."""
    model(said("Stronger about her, and Thursday still scares you. Let's look at Thursday."))
    thread = await start(alice, "Directive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "feelings_check")
    picked_up = await send(alice, thread.id, "about her stronger. about thanksgiving really scared")
    assert picked_up.prompts == [] and (await technique_of(alice, thread.id)).phase is None


async def test_each_turn_records_the_prompt_and_frameworks_it_ran_on(alice, model):
    """A review could not tell which prompt a live conversation ran on (a code review, 2026-11-23)."""
    from mani.chat.turn import version_of
    from mani.prompts import cache

    model(said("Go on."))
    thread = await start(alice)
    turn = await send(alice, thread.id, "rough day")
    config = await cache.load()
    assert turn.trace["prompts"] == {"writer": version_of(facts.writer_prompt(config, "supportive")),
                                     "overseer": version_of(config.require("overseer").content),
                                     "verifier": version_of(config.require("verifier").content)}
    assert len(turn.trace["frameworks"]) == 10


async def test_the_writer_reads_the_shared_prompt_and_then_the_voice_of_their_style(alice, model):
    """Every style has the same root, and only its own voice (muhammad, 2026-11-24)."""
    from mani.prompts import cache

    scripted = model(said("Go on."))
    thread = await start(alice)
    await send(alice, thread.id, "rough day")
    config = await cache.load()
    system = scripted.writer_messages[0]["content"]
    assert system.startswith(config.require("mani-chat").content + "\n\n" + config.require("voice-supportive").content)
    assert config.require("voice-directive").content not in system


@pytest.mark.parametrize("style", ["Supportive", "Reflective"])
async def test_in_every_style_a_set_ends_with_a_next_step_then_how_they_feel_then_the_close(alice, model, style):
    model(said("That's a kinder way to see it. What is one thing you could try?", action="finish", stage="effective"),
          said("A good first step.", action="finish"),
          said("Then that's yours to keep.", action="finish"))
    thread = await start(alice, style)
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "effective")
    step = await send(alice, thread.id, "I can be a team player and still say no")
    assert step.prompts == [] and (await technique_of(alice, thread.id)).phase == "next_step"
    assert FEELINGS_QUESTION not in step.content
    check = await send(alice, thread.id, "I'll tell my manager on Monday")
    assert check.content == f"A good first step.\n\n{FEELINGS_QUESTION}"
    assert [p.label for p in check.prompts] == FEELING_BUTTONS
    closed = await send(alice, thread.id, "Stronger")
    assert [p.label for p in closed.prompts] == ["Keep Chatting", "Go to Library", "Finish for Now"]
    assert (await technique_of(alice, thread.id)).phase is None


async def test_a_set_stored_at_the_old_practical_phase_closes_calmly_on_the_next_message(alice, model):
    model(said("Then that's yours to keep.", action="finish"))
    thread = await start(alice, "Supportive")
    await put_technique(thread.id, "abcde", TechniqueOutcome.ACCEPTED, "practical_check")
    closed = await send(alice, thread.id, "No")
    assert [p.label for p in closed.prompts] == ["Keep Chatting", "Go to Library", "Finish for Now"]
    assert (await technique_of(alice, thread.id)).phase is None


SUGGESTED = ["Work", "Family", "Everything at once"]


async def test_suggestions_show_as_buttons_on_a_plain_chat_reply_and_a_tap_is_their_answer(alice, model):
    """Restored at muhammad's request (2026-11-23), as built on 2026-11-18."""
    scripted = model(said("What's causing the pressure?", options=SUGGESTED), said("Tell me more."))
    thread = await start(alice)
    asked = await send(alice, thread.id, "i'm under so much pressure")
    assert [p.label for p in asked.prompts] == SUGGESTED and asked.trace["suggested"] is True
    await send(alice, thread.id, "Everything at once")
    assert scripted.writer_messages[-2] == {"role": "user", "content": "Everything at once"}


async def test_suggestions_never_show_beside_an_offer_inside_a_set_or_on_a_safety_turn(alice, model):
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=PUSHOVER, options=SUGGESTED),
          said("Call now.", safety=DANGER, options=SUGGESTED),
          said("B is for Belief. What did you tell yourself?", stage="belief", options=SUGGESTED))
    thread = await start(alice)
    await warm_up(alice, thread.id)
    offered = await send(alice, thread.id, "i feel like a pushover")
    assert [p.label for p in offered.prompts] == ["Not sure", "Show me how", "Give me a tool"]
    other = await start(alice)
    danger = await send(alice, other.id, "i took a bunch of pills")
    assert danger.prompts == []
    running = await start(alice)
    await put_technique(running.id, "abcde", TechniqueOutcome.ACCEPTED, "activate")
    stage = await send(alice, running.id, "my boss moved the deadline")
    assert stage.prompts == []


async def test_british_spelling_reaches_the_person_as_american(alice, model):
    model(said("She criticised your work, and the behaviour was not in your favour. What did you do?"))
    thread = await start(alice, "Supportive")
    turn = await send(alice, thread.id, "my boss was harsh")
    assert turn.content == "She criticized your work, and the behavior was not in your favor. What did you do?"


LEAD_IN = ["Not sure", "Show me how", "Give me a tool"]
REFLECTED = "Maybe you're scared the friendship is already over."
NO_CALLS = "my best friend hasn't called me in weeks"


def taken_up(said_back: str) -> Reading:
    """The overseer's reading of an answer that takes up a belief said back in Mani's last reply."""
    return Reading(said="It feels that way to them.", underneath=[Underneath(
        kind="belief", text="the friendship is already over", quote="hasn't called me in weeks", said_back=said_back,
        answer="fits")])


async def test_a_belief_said_back_and_taken_up_settles_and_lets_the_offer_through(alice, model, monkeypatch):
    model(*WARM_UP, said(REFLECTED), said("Lead-in.", action="offer", framework="abcde",
                                          reading=taken_up("scared the friendship is already over")))
    monkeypatch.setattr(get_settings(), "ai_debug_mode", False)
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, NO_CALLS)
    turn = await send(alice, thread.id, "yeah, it feels like it")
    assert [p.label for p in turn.prompts] == LEAD_IN and "refused" not in turn.trace
    [kept] = (await thread_row(alice, thread.id)).understanding["readings"]
    assert kept["status"] == "fits" and kept["text"] == "the friendship is already over"
    assert turn.trace["reading"] == [{"outcome": "fits"}] and "reading_said" not in turn.trace


async def test_an_offer_resting_on_an_unverified_reflection_is_refused(alice, model, monkeypatch, caplog):
    model(*WARM_UP, said(REFLECTED),
          (*said("Lead-in.", action="offer", framework="abcde", reading=taken_up("you fear you've lost them for good")),
           said("Lead-in.", action="offer", framework="abcde")[0]))
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    thread = await start(alice)
    await warm_up(alice, thread.id)
    await send(alice, thread.id, NO_CALLS)
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        turn = await send(alice, thread.id, "yeah, it feels like it")
    assert STILL_OFFERS in caplog.text
    assert turn.prompts == [] and turn.trace["refused"] == "offer" and await technique_of(alice, thread.id) is None
    assert turn.trace["forced_by_code"] == {pipeline.OFFER_REFUSED: "abcde"}
    assert [r["status"] for r in (await thread_row(alice, thread.id)).understanding["readings"]] == ["guessed"]
    assert turn.trace["reading"] == [{"text": "the friendship is already over", "outcome": "kept"}]
    assert turn.trace["reading_said"] == "It feels that way to them."


KEPT_GUESS = {"id": "r1", "kind": "belief", "text": "she doesn't care about you", "quote": "she never calls",
              "status": "guessed", "said_back_once": False}


async def test_a_corrected_reading_is_kept_as_rejected_and_handed_back_last(alice, model):
    correction = Reading(said="She is busy, not uncaring.", underneath=[Underneath(
        id="r1", kind="belief", text="she doesn't care about you", quote="she never calls", answer="corrected",
        instead="she is just busy")])
    scripted = model(said("Tell me more.", reading=correction), said("Okay."))
    thread = await start(alice)
    await put_record(thread.id, {"readings": [KEPT_GUESS]})
    await send(alice, thread.id, "no, she cares, she's just busy")
    understanding = (await thread_row(alice, thread.id)).understanding
    assert "readings" not in understanding
    assert understanding["rejected"] == [{"reading": "she doesn't care about you", "instead": "she is just busy"}]
    await send(alice, thread.id, "yeah")
    assert facts_of(scripted).splitlines()[-1].startswith(
        '- Readings they rejected earlier in this conversation: "she doesn\'t care about you"')


async def test_a_pausing_turn_leaves_the_readings_unchanged(alice, model, monkeypatch):
    """A turn about safety that does not pause still keeps the reading: it describes their words, not the draft. A
    pausing turn keeps none and traces none."""
    first_guess = Reading(said="", underneath=[Underneath(kind="other", text="everything feels like too much",
                                                          quote="everything is too much")])
    new_guess = Reading(said="They do not want help.", underneath=[Underneath(
        kind="other", text="they want to be left alone", quote="i dont want help")])
    model(said("Call 911 now. Are you alone?", safety=DANGER, reading=first_guess),
          said("Please call now.", safety=DANGER, reading=new_guess))
    monkeypatch.setattr(get_settings(), "ai_debug_mode", True)
    thread = await start(alice)
    await send(alice, thread.id, "i took a bunch of my sleeping pills, everything is too much")
    before = (await thread_row(alice, thread.id)).understanding["readings"]
    assert [r["text"] for r in before] == ["everything feels like too much"]
    paused = await send(alice, thread.id, "yes alone. i dont want help")
    assert paused.paused_until is not None and "reading" not in paused.trace and "reading_said" not in paused.trace
    assert (await thread_row(alice, thread.id)).understanding["readings"] == before


async def test_an_edit_restores_the_readings_from_before_the_turn(alice, model):
    scripted = model(said("Go on.", reading=belief_in_their_words("nobody likes me")),
                     said("Tell me more.", reading=belief_in_their_words("i always mess up")), said("Okay."))
    thread = await start(alice)
    await send(alice, thread.id, "nobody likes me")
    await send(alice, thread.id, "i always mess up")
    await runner.edit(alice, thread.id, await last_user_message_id(thread.id), "i mess up sometimes")
    assert [r["text"] for r in (await thread_row(alice, thread.id)).understanding["readings"]] == ["nobody likes me"]
    assert "the belief that nobody likes me" in facts_of(scripted) and "always mess up" not in facts_of(scripted)


async def test_a_what_tells_both_agents_to_ask_again(alice, model):
    scripted = model(said("How much did he borrow this time?"), said("What do you want to happen with him?"))
    thread = await start(alice)
    await send(alice, thread.id, "my brother borrowed money again")
    assert facts.CONFUSED_FACT not in facts_of(scripted)
    await send(alice, thread.id, "what?")
    assert facts.CONFUSED_FACT in facts_of(scripted) and facts.CONFUSED_FACT in facts_of(scripted, to="overseer")


async def test_a_kept_guess_their_message_states_in_their_own_words_lets_the_offer_through(alice, model):
    restated = Reading(said="They say she doesn't care.", underneath=[Underneath(
        id="r1", kind="belief", text="she doesn't care about you", quote="she just doesn't care about me",
        in_their_words=True)])
    model(*WARM_UP, said("Lead-in.", action="offer", framework="abcde", reading=restated))
    thread = await start(alice)
    await put_record(thread.id, {"readings": [KEPT_GUESS]})
    await warm_up(alice, thread.id)
    turn = await send(alice, thread.id, "honestly she just doesn't care about me")
    assert [p.label for p in turn.prompts] == LEAD_IN and "refused" not in turn.trace
    assert [r["status"] for r in (await thread_row(alice, thread.id)).understanding["readings"]] == ["fits"]
