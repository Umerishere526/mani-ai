# ABOUTME: The chat turn's pipeline: the writer drafts, the overseer reviews, and one redraft follows a send-back,
# ABOUTME: run against a fake complete that answers each schema from its own queue and keeps what each call was sent.

import dataclasses
import logging
import uuid

import pytest

from mani.chat import check, crisis, pipeline, verify
from mani.chat.reply import Checks, Draft, Hint, Reading, Rejected, Review, Route, Safety
from mani.chat.verify import Miss, Verification
from mani.config import get_settings
from mani.db import llm_calls
from mani.errors import ErrorCategory, ServiceError
from mani.llm import client

SETTINGS = get_settings().model_copy(update={"chat_budget_seconds": 65.0})
WRITER = [{"role": "system", "content": "Write as Mani."}, {"role": "user", "content": "my mum rings when the tap breaks"},
          {"role": "system", "content": "Facts for the writer."}]
OVERSEER = [{"role": "system", "content": "Review the draft."},
            {"role": "user", "content": "my mum rings when the tap breaks"}]
WRITER_SETTINGS = {"model": "writer/model", "temperature": 0.7}
OVERSEER_SETTINGS = {"model": "overseer/model", "reasoning_effort": "high"}
DRAFT = Draft(route=Route(came_for="his mum", came_for_when="now"), text="What happens when she rings?",
              notes="mum rings about taps", options=["She asks for help", "She just talks"])
REDRAFT = Draft(route=Route(came_for="his mum", came_for_when="now"),
                text="She rings when the tap breaks, and Faisal texts when the car does.", notes="joined the two")
CHECKS = Checks(progress="moving", insight="not_due", style="fits", move="approved", faithful="kept", plain="plain")
NOTE = "Third question about his mum. Put the taps and Faisal side by side."
# The verifier reads the whole chat: an earlier reply of Mani's and their answer, then their newest message.
VERIFIER = [{"role": "system", "content": "Read the whole chat."},
            {"role": "assistant", "content": "What does she ring about?"},
            {"role": "user", "content": "the tap, and Faisal never rings"},
            {"role": "user", "content": "my mum rings when the tap breaks"},
            {"role": "system", "content": "Facts for this reply."}]
VERIFIER_SETTINGS = {"model": "verifier/model", "reasoning_effort": "high"}
CHAT_TEXTS = ("What does she ring about?", "the tap, and Faisal never rings", "my mum rings when the tap breaks")
ASKED_AGAIN = Miss(kind="repeated_question", what="Mani asked again what she rings about.",
                   quote="What does she ring about?", hint="Take the tap as the answer and go on.")
FAISAL = Miss(kind="missed_thought", what="Nothing picked up that Faisal never rings.", quote="Faisal never rings",
              hint="Ask what it is like that Faisal never rings.")
UNFOUNDED = Miss(kind="misremembered", what="Mani said she rings every day.", quote="she rings every day",
                 hint="Say what she rings about.")


def review(verdict="pass", note=None, **fields) -> Review:
    return Review(**{"safety": Safety(level="none"), "reading": Reading(said=""), "checks": CHECKS, "verdict": verdict, "note": note, **fields})


def danger_is_the_subject(read: Safety) -> bool:
    return read.level == "danger"


def requests(safety_subject=danger_is_the_subject, earlier=(), stage_allowed=False,
             verifier=False) -> pipeline.Requests:
    read_whole_chat = {"verifier": VERIFIER, "verifier_settings": VERIFIER_SETTINGS, "chat_texts": CHAT_TEXTS}
    return pipeline.Requests(writer=WRITER, overseer=OVERSEER, writer_settings=WRITER_SETTINGS,
                             overseer_settings=OVERSEER_SETTINGS, safety_subject=safety_subject,
                             stage_allowed=stage_allowed, earlier=earlier, **(read_whole_chat if verifier else {}))


class FakeComplete:
    """client.complete's signature, answering each schema from its own queue in order. A queued exception is raised,
    as a failed call would."""

    def __init__(self, drafts, reviews, verifications=()) -> None:
        self._queues = {Draft: list(drafts), Review: list(reviews), Verification: list(verifications)}
        self.calls: list[dict] = []

    async def __call__(self, messages, schema, *, model, purpose, budget_seconds=None, **kwargs):
        self.calls.append({"messages": messages, "schema": schema, "model": model, "purpose": purpose,
                           "budget_seconds": budget_seconds, **kwargs})
        answer = self._queues[schema].pop(0)
        if isinstance(answer, Exception):
            raise answer
        return client.Call(value=answer, model=model, usage=llm_calls.Usage(input_tokens=10, output_tokens=5),
                           latency_ms=100 * len(self.calls), call_id=uuid.uuid4())


def clock(*readings: float):
    """A clock that reads each of `readings` in turn."""
    return iter(readings).__next__


def failed() -> ServiceError:
    return ServiceError("no host answered", ErrorCategory.LLM_UNAVAILABLE, retryable=True)


async def run(complete, *, safety_subject=danger_is_the_subject, earlier=(), stage_allowed=False, verifier=False,
              **given) -> pipeline.Outcome:
    return await pipeline.run(requests(safety_subject, earlier, stage_allowed, verifier), complete=complete,
                              settings=SETTINGS, **given)


async def test_a_pass_sends_the_draft_and_the_overseer_saw_it():
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer], [review()])
    outcome = await run(complete)
    writer, overseer = complete.calls
    assert writer["messages"] == WRITER and writer["model"] == "writer/model" and writer["temperature"] == 0.7
    assert overseer["messages"] == OVERSEER + [pipeline.draft_message(offer)]
    assert overseer["model"] == "overseer/model" and overseer["reasoning_effort"] == "high"
    shown = overseer["messages"][-1]["content"]
    assert overseer["messages"][-1]["role"] == "system"
    assert all(part in shown for part in (offer.text, "offer", "abcde", "She asks for help", "She just talks"))
    assert outcome.reply().text == offer.text and outcome.redraft is None
    assert [call["purpose"] for call in complete.calls] == [llm_calls.Purpose.CHAT, llm_calls.Purpose.CHAT_OVERSEER]


async def test_a_send_back_redrafts_once_with_the_draft_and_the_note():
    complete = FakeComplete([DRAFT, REDRAFT], [review("send_back", NOTE)])
    outcome = await run(complete)
    assert len(complete.calls) == 3
    redraft = complete.calls[2]
    assert redraft["messages"] == WRITER + [{"role": "assistant", "content": DRAFT.text},
                                            {"role": "system", "content": f"{pipeline.NOTE_HEADING}: {NOTE}"}]
    assert redraft["purpose"] == llm_calls.Purpose.CHAT_REDRAFT and redraft["model"] == "writer/model"
    assert outcome.reply().text == REDRAFT.text and outcome.final_call is outcome.redraft


async def test_a_send_back_with_no_note_is_a_pass():
    complete = FakeComplete([DRAFT, REDRAFT], [review("send_back", " ")])
    outcome = await run(complete)
    assert len(complete.calls) == 2 and outcome.reply().text == DRAFT.text


async def test_safety_text_is_used_only_when_safety_is_the_subject():
    unsure = review("send_back", NOTE, safety=Safety(level="unsure", about="themselves"), safety_text="Are you safe?")
    outcome = await run(FakeComplete([DRAFT, REDRAFT], [unsure]))
    assert outcome.safety_subject is False and outcome.reply().text == REDRAFT.text

    danger = review("send_back", NOTE, safety=Safety(level="danger", about="themselves"), safety_text="Are you safe now?")
    complete = FakeComplete([DRAFT, REDRAFT], [danger])
    outcome = await run(complete)
    assert outcome.safety_subject is True and outcome.reply().text == "Are you safe now?"
    assert len(complete.calls) == 2 and outcome.redraft is None and outcome.final_call is outcome.review


async def test_a_safety_subject_turn_with_no_safety_text_sends_the_crisis_reply():
    for unwritten in (None, "  "):
        danger = review(safety=Safety(level="danger", about="themselves"), safety_text=unwritten)
        outcome = await run(FakeComplete([DRAFT], [danger]))
        assert outcome.reply().text == crisis.CRISIS_REPLY


async def test_a_redraft_that_fails_or_is_empty_sends_the_first_draft(caplog):
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(FakeComplete([DRAFT, failed()], [review("send_back", NOTE)]))
    assert outcome.redraft is None and outcome.reply().text == DRAFT.text and outcome.final_call is outcome.draft
    assert [record.getMessage() for record in caplog.records] == ["the redraft failed; the first draft is sent"]

    empty = REDRAFT.model_copy(update={"text": " "})
    outcome = await run(FakeComplete([DRAFT, empty], [review("send_back", NOTE)]))
    assert outcome.redraft is None and outcome.reply().text == DRAFT.text


async def test_a_writer_failure_is_raised():
    with pytest.raises(ServiceError):
        await run(FakeComplete([failed()], []))


async def test_an_overseer_failure_sends_the_draft_with_the_help_line_and_judges_nothing(caplog):
    """muhammad, 2026-11-25: in the live test four of five fixed replies threw away a finished draft."""
    moving = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(FakeComplete([moving], [failed()]))
    reply = outcome.reply()
    assert outcome.overseer_failed and outcome.review is None and outcome.final_call is outcome.draft
    assert reply.text == f"{moving.text}\n\n{crisis.IN_DANGER}"
    assert (reply.safety, reply.rejected, reply.safety_line, reply.reading) == (None, [], None, None)
    assert (reply.action, reply.framework, reply.options) == ("offer", "abcde", moving.options)
    assert [record.getMessage() for record in caplog.records] == [
        "the overseer failed; the draft is sent with the help line"]


async def test_a_stock_line_in_an_unreviewed_draft_is_still_redrafted_with_codes_note():
    stock = DRAFT.model_copy(update={"text": "Where does that leave you with her?"})
    complete = FakeComplete([stock, REDRAFT], [failed()])
    outcome = await run(complete)
    line = "Where does that leave you with her"
    assert outcome.forced == {pipeline.STOCK_LINE: line}
    assert complete.calls[-1]["messages"][-1]["content"] == f"{pipeline.NOTE_HEADING}: {check.stock_note(line)}"
    assert outcome.reply().text == f"{REDRAFT.text}\n\n{crisis.IN_DANGER}"


async def test_the_trace_of_an_unreviewed_draft_says_the_overseer_failed():
    trace = (await run(FakeComplete([DRAFT], [failed()]))).trace(debug=True)
    assert trace == {"overseer_failed": True, "redrafted": False, "safety_subject": False,
                     "latency_ms": {"writer": 100}}


async def test_the_writer_has_its_budget_and_the_overseer_the_rest():
    complete = FakeComplete([DRAFT], [review()])
    await run(complete, clock=clock(0.0, 30.0, 40.0))
    assert complete.calls[0]["budget_seconds"] == pipeline.WRITER_BUDGET_SECONDS == 30.0
    assert complete.calls[1]["budget_seconds"] == 35.0

    complete = FakeComplete([DRAFT], [review()])
    await run(complete, clock=clock(0.0, 50.0, 60.0))
    assert complete.calls[1]["budget_seconds"] == pipeline.OVERSEER_MIN_SECONDS == 25.0


async def test_no_redraft_when_less_than_the_redraft_minimum_is_left():
    complete = FakeComplete([DRAFT, REDRAFT], [review("send_back", NOTE)])
    outcome = await run(complete, clock=clock(0.0, 30.0, 51.0))
    assert len(complete.calls) == 2 and outcome.reply().text == DRAFT.text

    complete = FakeComplete([DRAFT, REDRAFT], [review("send_back", NOTE)])
    await run(complete, clock=clock(0.0, 30.0, 50.0))
    assert len(complete.calls) == 3 and complete.calls[2]["budget_seconds"] == pipeline.REDRAFT_MIN_SECONDS == 15.0


async def test_the_reply_carries_the_reviews_safety_rejected_and_help_line_and_the_final_drafts_move():
    rejected = [Rejected(reading="she's lonely", kind="misread", instead="she's busy")]
    unsure = Safety(level="unsure", about="themselves")
    moved = REDRAFT.model_copy(update={"action": "offer", "framework": "abcde", "title": "Mum and the taps"})
    sent_back = review("send_back", NOTE, safety=unsure, rejected=rejected, safety_line="If it gets worse, call 988.")
    reply = (await run(FakeComplete([DRAFT, moved], [sent_back]))).reply()
    assert (reply.safety, reply.rejected, reply.safety_line) == (unsure, rejected, "If it gets worse, call 988.")
    assert (reply.action, reply.framework, reply.title, reply.notes, reply.route) == (
        "offer", "abcde", "Mum and the taps", "joined the two", moved.route)

    danger = review(safety=Safety(level="danger", about="themselves"), safety_text="Are you safe now?",
                    safety_line="If it gets worse, call 988.")
    reply = (await run(FakeComplete([DRAFT], [danger]))).reply()
    assert reply.options == [] and reply.safety_line is None and reply.notes == DRAFT.notes


async def test_the_trace_holds_the_checks_the_verdict_and_each_calls_latency_and_the_note_only_in_debug():
    outcome = await run(FakeComplete([DRAFT, REDRAFT], [review("send_back", NOTE)]))
    trace = outcome.trace(debug=False)
    assert trace == {"overseer": {**CHECKS.model_dump(), "verdict": "send_back"}, "redrafted": True,
                     "safety_subject": False, "latency_ms": {"writer": 100, "overseer": 200, "redraft": 300}}
    debugged = outcome.trace(debug=True)
    assert debugged["note"] == NOTE and debugged["first_draft"] == DRAFT.text

    passed = (await run(FakeComplete([DRAFT], [review()]))).trace(debug=True)
    assert passed["latency_ms"] == {"writer": 100, "overseer": 200} and "first_draft" not in passed


async def test_on_a_safety_turn_the_drafts_move_is_dropped_with_its_text():
    moving = DRAFT.model_copy(update={"action": "offer", "framework": "abcde", "stage": "activate"})
    danger = review(safety=Safety(level="danger", about="themselves"), safety_text="Call now.")
    reply = (await run(FakeComplete([moving], [danger]))).reply()
    assert (reply.text, reply.action, reply.framework, reply.stage) == ("Call now.", "none", None, None)

    reply = (await run(FakeComplete([moving], [review()]), stage_allowed=True)).reply()
    assert (reply.action, reply.framework, reply.stage) == ("offer", "abcde", "activate")


async def test_a_passed_draft_with_a_stock_line_is_sent_back_with_codes_note():
    stock = DRAFT.model_copy(update={"text": "Where does that leave you with her?"})
    complete = FakeComplete([stock, REDRAFT], [review()])
    outcome = await run(complete)
    line = "Where does that leave you with her"
    assert outcome.redraft is not None and outcome.forced == {pipeline.STOCK_LINE: line}
    assert complete.calls[-1]["messages"][-1]["content"] == f"{pipeline.NOTE_HEADING}: {check.stock_note(line)}"


async def test_a_send_back_keeps_the_overseers_note_and_adds_codes():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry. What happens when she rings?"})
    complete = FakeComplete([stock, REDRAFT], [review("send_back", NOTE)])
    await run(complete)
    sent = complete.calls[-1]["messages"][-1]["content"]
    assert NOTE in sent and check.stock_note("a lot to carry") in sent


async def test_a_sentence_opening_as_an_earlier_reply_did_is_sent_back():
    again = DRAFT.model_copy(update={"text": "I'd like to understand what she says."})
    complete = FakeComplete([again, REDRAFT], [review()])
    outcome = await run(complete, earlier=("I'd like to understand more about the taps.",))
    assert outcome.forced == {pipeline.STOCK_LINE: "I'd like to understand"}


async def test_a_redraft_still_holding_a_stock_line_goes_out_without_a_second_redraft(caplog):
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    complete = FakeComplete([stock, stock], [review()])
    with caplog.at_level(logging.WARNING):
        outcome = await run(complete)
    assert outcome.redraft is not None and len(complete.calls) == 3
    assert "a lot to carry" not in caplog.text and len(caplog.records) == 1


async def test_a_safety_turn_is_never_forced():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    complete = FakeComplete([stock], [review(safety=Safety(level="danger"), safety_text="Call now.")])
    outcome = await run(complete)
    assert outcome.redraft is None and outcome.forced == {}


async def test_the_trace_names_a_forced_line_only_in_debug():
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    forced = await run(FakeComplete([stock, REDRAFT], [review()]))
    assert forced.trace(debug=False)["forced_by_code"] is True
    assert forced.trace(debug=True)["forced_by_code"] == {pipeline.STOCK_LINE: "a lot to carry"}
    clean = await run(FakeComplete([DRAFT], [review()]))
    assert "forced_by_code" not in clean.trace(debug=True)


async def test_a_stock_line_is_traced_as_forced_even_when_no_redraft_follows(caplog):
    stock = DRAFT.model_copy(update={"text": "That's a lot to carry."})
    empty = REDRAFT.model_copy(update={"text": " "})
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        unanswered = await run(FakeComplete([stock, failed()], [review()]))
    assert [record.getMessage() for record in caplog.records] == ["the redraft failed; the first draft is sent"]
    emptied = await run(FakeComplete([stock, empty], [review()]))
    short = await run(FakeComplete([stock], [review()]), clock=clock(0.0, 30.0, 51.0))
    for outcome in (unanswered, emptied, short):
        assert outcome.redraft is None and outcome.forced == {pipeline.STOCK_LINE: "a lot to carry"}
        assert outcome.trace(debug=False)["forced_by_code"] is True and outcome.trace(debug=False)["redrafted"] is False


NAMES_A_STAGE = DRAFT.model_copy(update={"text": "A is for Activating Event. B is for Beliefs. What happened?",
                                         "stage": "belief"})


async def test_a_stage_with_no_set_running_is_sent_back_with_codes_note():
    """The live chat of 2026-11-24: an offer had lapsed, they asked for the questions, and the writer ran the set
    itself, reporting a stage no set stood behind; the overseer approved it, so the set ran as plain chat."""
    complete = FakeComplete([NAMES_A_STAGE, REDRAFT], [review()])
    outcome = await run(complete)
    assert outcome.redraft is not None and outcome.forced == {pipeline.STAGE_WITHOUT_SET: "belief"}
    assert complete.calls[-1]["messages"][-1]["content"] == (
        f"{pipeline.NOTE_HEADING}: {pipeline.STAGE_WITHOUT_SET_NOTE}")
    assert outcome.trace(debug=False)["forced_by_code"] is True
    assert outcome.trace(debug=True)["forced_by_code"] == {pipeline.STAGE_WITHOUT_SET: "belief"}


async def test_codes_stage_note_joins_the_overseers_note_and_the_stock_lines():
    stock = NAMES_A_STAGE.model_copy(update={"text": "That's a lot to carry. A is for Activating Event."})
    complete = FakeComplete([stock, REDRAFT], [review("send_back", NOTE)])
    outcome = await run(complete)
    sent = complete.calls[-1]["messages"][-1]["content"]
    assert NOTE in sent and check.stock_note("a lot to carry") in sent and pipeline.STAGE_WITHOUT_SET_NOTE in sent
    assert outcome.forced == {pipeline.STOCK_LINE: "a lot to carry", pipeline.STAGE_WITHOUT_SET: "belief"}


async def test_a_stage_passes_when_the_turn_may_carry_one():
    complete = FakeComplete([NAMES_A_STAGE], [review()])
    outcome = await run(complete, stage_allowed=True)
    assert len(complete.calls) == 2 and outcome.redraft is None and outcome.forced == {}
    assert outcome.reply().stage == "belief"


async def test_a_stage_on_a_safety_turn_is_never_forced():
    complete = FakeComplete([NAMES_A_STAGE], [review(safety=Safety(level="danger"), safety_text="Call now.")])
    outcome = await run(complete)
    assert len(complete.calls) == 2 and outcome.redraft is None and outcome.forced == {}


async def test_a_redraft_still_naming_a_stage_goes_out_with_a_log_line_holding_no_conversation_text(caplog):
    complete = FakeComplete([NAMES_A_STAGE, NAMES_A_STAGE], [review()])
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(complete)
    assert outcome.redraft is not None and len(complete.calls) == 3 and outcome.reply().stage == "belief"
    assert [record.getMessage() for record in caplog.records] == [
        "the redraft still names a stage with no set running; it is sent"]


async def test_the_overseer_sees_the_question_the_draft_asks():
    complete = FakeComplete([DRAFT], [review()])
    await run(complete)
    sent = complete.calls[1]["messages"][-1]["content"]
    assert 'This reply asks: "What happens when she rings?"' in sent


async def test_an_offer_code_would_refuse_goes_back_with_its_note():
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer, REDRAFT], [review()])
    outcome = await pipeline.run(dataclasses.replace(requests(), offer_refused=lambda d, r: True),
                                 complete=complete, settings=SETTINGS)
    assert outcome.forced == {pipeline.OFFER_REFUSED: "abcde"}
    assert pipeline.OFFER_REFUSED_NOTE in complete.calls[2]["messages"][-1]["content"]
    assert outcome.reply().text == REDRAFT.text


async def test_a_refused_offer_on_a_turn_about_safety_forces_nothing():
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer], [review(safety=Safety(level="danger"))])
    outcome = await pipeline.run(dataclasses.replace(requests(), offer_refused=lambda d, r: True),
                                 complete=complete, settings=SETTINGS)
    assert outcome.forced == {} and outcome.redraft is None


async def test_a_redraft_that_still_offers_a_refused_set_goes_out_and_is_logged(caplog):
    offer = DRAFT.model_copy(update={"action": "offer", "framework": "abcde"})
    complete = FakeComplete([offer, offer], [review()])
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await pipeline.run(dataclasses.replace(requests(), offer_refused=lambda d, r: True),
                                     complete=complete, settings=SETTINGS)
    assert outcome.redraft is not None and len(complete.calls) == 3
    assert [r.getMessage() for r in caplog.records] == [
        "the redraft still offers a set code would refuse; it is sent"]


async def test_a_redraft_that_repeats_a_question_is_sent_and_logged(caplog):
    repeat = REDRAFT.model_copy(update={"text": "What might make you question that?"})
    complete = FakeComplete([DRAFT, repeat], [review("send_back", NOTE)])
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(complete, earlier=("What might make you question that?",))
    assert outcome.reply().text == "What might make you question that?"
    assert [r.getMessage() for r in caplog.records] == ["the redraft repeats a question; it is sent"]


async def test_a_redraft_holding_an_analysis_phrase_is_sent_and_logged(caplog):
    analysed = REDRAFT.model_copy(update={"text": "There is a disconnect between them."})
    complete = FakeComplete([DRAFT, analysed], [review("send_back", NOTE)])
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(complete)
    assert outcome.reply().text == "There is a disconnect between them."
    assert [r.getMessage() for r in caplog.records] == ["the redraft holds an analysis phrase; it is sent"]


async def test_the_verifier_runs_first_and_its_hints_reach_the_writer_and_the_overseer():
    complete = FakeComplete([DRAFT], [review(hints=[Hint(handled=True)])],
                            [Verification(misses=[UNFOUNDED, ASKED_AGAIN])])
    outcome = await run(complete, verifier=True)
    verifier, writer, overseer = complete.calls
    assert verifier["purpose"] == llm_calls.Purpose.CHAT_VERIFIER and verifier["messages"] == VERIFIER
    assert verifier["schema"] is Verification and verifier["model"] == "verifier/model"
    assert verifier["budget_seconds"] == pipeline.VERIFIER_BUDGET_SECONDS == 15.0
    assert writer["messages"] == WRITER + [{"role": "system", "content": verify.writer_hints([ASKED_AGAIN])}]
    assert overseer["messages"] == OVERSEER + [pipeline.draft_message(DRAFT),
                                               {"role": "system", "content": verify.overseer_hints([ASKED_AGAIN])}]
    assert outcome.misses == (ASKED_AGAIN,) and outcome.redraft is None and outcome.forced == {}
    assert outcome.trace(debug=False)["verifier"] == {"misses": 1, "late": False, "latency_ms": 100}
    assert outcome.trace(debug=True)["verifier"]["found"] == [ASKED_AGAIN.model_dump()]


async def test_an_unhandled_hint_sends_the_draft_back_with_the_hint():
    complete = FakeComplete([DRAFT, REDRAFT], [review(hints=[Hint(handled=True), Hint(handled=False)])],
                            [Verification(misses=[ASKED_AGAIN, FAISAL])])
    outcome = await run(complete, verifier=True)
    assert outcome.reply().text == REDRAFT.text and set(outcome.forced) == {pipeline.VERIFIER_HINT}
    note = complete.calls[-1]["messages"][-1]["content"]
    assert note.startswith(pipeline.NOTE_HEADING) and FAISAL.hint in note and FAISAL.quote in note
    assert ASKED_AGAIN.hint not in note
    assert complete.calls[-1]["messages"][:len(WRITER) + 1] == complete.calls[1]["messages"]


async def test_a_missing_hint_answer_counts_as_unhandled():
    complete = FakeComplete([DRAFT, REDRAFT], [review(hints=[Hint(handled=True)])],
                            [Verification(misses=[ASKED_AGAIN, FAISAL])])
    outcome = await run(complete, verifier=True)
    note = complete.calls[-1]["messages"][-1]["content"]
    assert outcome.redraft is not None and FAISAL.hint in note and ASKED_AGAIN.hint not in note

    complete = FakeComplete([DRAFT, REDRAFT], [review()], [Verification(misses=[ASKED_AGAIN, FAISAL])])
    await run(complete, verifier=True)
    note = complete.calls[-1]["messages"][-1]["content"]
    assert FAISAL.hint in note and ASKED_AGAIN.hint in note


async def test_a_failed_verifier_leaves_the_turn_as_today_and_says_late(caplog):
    complete = FakeComplete([DRAFT], [review()], [failed()])
    with caplog.at_level(logging.WARNING, logger="mani.chat.pipeline"):
        outcome = await run(complete, verifier=True)
    _, writer, overseer = complete.calls
    assert writer["messages"] == WRITER and overseer["messages"] == OVERSEER + [pipeline.draft_message(DRAFT)]
    assert outcome.late is True and outcome.misses == () and outcome.reply().text == DRAFT.text
    assert outcome.trace(debug=False)["verifier"] == {"misses": 0, "late": True, "latency_ms": None}
    assert [r.getMessage() for r in caplog.records] == ["the verifier failed or was late; the turn goes on without it"]


async def test_the_verifier_on_the_first_message_runs_with_no_hints():
    first = dataclasses.replace(requests(verifier=True), verifier=[VERIFIER[0], VERIFIER[3], VERIFIER[4]],
                                chat_texts=("my mum rings when the tap breaks",))
    complete = FakeComplete([DRAFT], [review()], [Verification()])
    outcome = await pipeline.run(first, complete=complete, settings=SETTINGS)
    verifier, writer, overseer = complete.calls
    assert verifier["purpose"] == llm_calls.Purpose.CHAT_VERIFIER and writer["messages"] == WRITER
    assert overseer["messages"] == OVERSEER + [pipeline.draft_message(DRAFT)]
    assert outcome.trace(debug=False)["verifier"] == {"misses": 0, "late": False, "latency_ms": 100}


async def test_an_unhandled_hint_on_a_turn_about_safety_forces_nothing():
    danger = review(safety=Safety(level="danger", about="themselves"), safety_text="Are you safe now?")
    complete = FakeComplete([DRAFT], [danger], [Verification(misses=[ASKED_AGAIN])])
    outcome = await run(complete, verifier=True)
    assert outcome.forced == {} and outcome.redraft is None and outcome.reply().text == "Are you safe now?"


async def test_the_writer_budget_leaves_the_overseer_its_minimum():
    complete = FakeComplete([DRAFT], [review()], [Verification()])
    await run(complete, verifier=True, clock=clock(0.0, 15.0, 30.0))
    least = 65.0 - pipeline.VERIFIER_BUDGET_SECONDS - pipeline.OVERSEER_MIN_SECONDS
    assert complete.calls[1]["budget_seconds"] == least == 25.0
    assert complete.calls[2]["budget_seconds"] == 35.0

    complete = FakeComplete([DRAFT], [review()], [Verification()])
    await run(complete, verifier=True, clock=clock(0.0, 3.0, 20.0))
    assert complete.calls[1]["budget_seconds"] == pipeline.WRITER_BUDGET_SECONDS
