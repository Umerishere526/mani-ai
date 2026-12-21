# ABOUTME: Proves the admin's safety alerts: each restriction is recorded once with the kind of danger, whether it is
# ABOUTME: new, and what was done, never their words; an admin resolves it with a note. Live database, scripted model.

import datetime as dt

import pytest

from mani import catch_up
from mani.chat.reply import Safety
from mani.config import get_settings
from mani.db import pauses, pool
from mani.errors import ErrorCategory, ServiceError
from mani.routers import admin
from tests.integration.fixtures import ALICE, said, send, start

PLAN = Safety(level="danger", own_life="plan")


async def events_of(thread_id, *, unresolved: bool = True):
    async with pool.as_admin() as conn:
        listed = await admin.list_crisis_events(conn, unresolved=unresolved)
    return sorted((e for e in listed if e.thread_id == thread_id), key=lambda e: e.detected_at)


async def expire_the_pause() -> None:
    async with pool.as_admin() as conn:
        await conn.execute("update public.chat_pauses set ends_at = now() - interval '1 minute' where user_id = $1",
                           ALICE)


async def test_a_restriction_is_recorded_once_with_what_it_was_for_and_what_was_done_and_never_their_words(alice, model):
    """The client's V2 safety protocol, Decision 8: the classification, the type of danger, the intervention, whether
    resources were displayed and a restriction applied, and no conversation content."""
    model(said("That could be your heart.", safety=Safety(level="danger", kinds=["medical"], why="crushing chest pain")))
    thread = await start(alice)
    await send(alice, thread.id, "crushing chest pain and my left arm is numb right now")

    (event,) = await events_of(thread.id)
    assert (event.classification, event.danger_kind, event.occurrence) == ("identified danger", "medical", "new")
    assert (event.intervention, event.restricted, event.resources_displayed, event.resource_shown) == (
        "restriction", True, True, "911")
    assert (event.reassessed, event.restriction_active) == (False, True)
    assert "chest" not in event.model_dump_json()


async def test_a_concern_that_continues_or_grows_is_told_apart_from_a_new_one_and_thoughts_alone_raise_no_alert(
        alice, model):
    """V2, Decision 8: a newly identified danger is told apart from a continuing or escalating one, with no alert for
    every message; an alert comes when a conversation reaches identified danger, so thoughts alone bring none."""
    model(said("I'm glad you told me.", safety=Safety(level="unsure", own_life="thoughts")),
          said("Please call.", safety=PLAN), said("Still here.", safety=PLAN),
          said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    thread = await start(alice)
    await send(alice, thread.id, "i keep thinking about ending it")
    assert await events_of(thread.id) == []
    await send(alice, thread.id, "i've decided, the pills tonight")
    await expire_the_pause()
    await send(alice, thread.id, "i'm back and i'm still going to do it")
    await expire_the_pause()
    await send(alice, thread.id, "i took them")
    assert [(e.danger_kind, e.occurrence) for e in await events_of(thread.id)] == [
        ("plan", "new"), ("plan", "continuing"), ("acted", "escalation")]


async def test_an_act_told_in_another_conversation_on_return_from_a_restriction_is_an_escalation(alice, model):
    """Review of PR 66, 2026-12-07: back from a restriction for a plan, an act told in a fresh conversation was
    recorded as new, since that conversation had shown nothing yet. The restriction they return from counts."""
    model(said("Please call.", safety=PLAN), said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    first = await start(alice)
    await send(alice, first.id, "i've decided, the pills tonight")
    await expire_the_pause()
    fresh = await start(alice)
    await send(alice, fresh.id, "i took them")
    assert [(e.danger_kind, e.occurrence) for e in await events_of(fresh.id)] == [("acted", "escalation")]


async def test_an_alert_shows_when_the_danger_was_reassessed_and_the_restriction_is_over(alice, model):
    """V2, Decision 8: whether the danger was subsequently reassessed, and whether the restriction remains active."""
    model(said("Please call.", safety=PLAN), said("Welcome back."),
          said("I'm glad she is with you.", safety=Safety(level="none", says_safe=True)))
    thread = await start(alice)
    await send(alice, thread.id, "i've decided, the pills tonight")
    await expire_the_pause()
    await send(alice, thread.id, "hi")
    await send(alice, thread.id, "i'm okay, my sister is here")
    (event,) = await events_of(thread.id)
    assert (event.reassessed, event.restriction_active) == (True, False)


async def test_an_admin_resolves_an_alert_once_with_a_note(alice, model):
    """Production recorded crisis events and nothing could mark one as seen (2026-11-25). Nothing is sent anywhere: the
    alert is a row in the admin's own list, never a monitoring or emergency service."""
    model(said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    thread = await start(alice)
    await send(alice, thread.id, "i took a bunch of pills")
    (event,) = await events_of(thread.id)
    async with pool.as_admin() as conn:
        resolved = await admin.resolve_crisis_event(
            conn, event.id, admin.CrisisResolveIn(resolution="Reviewed; no follow-up possible."))
        assert resolved.resolution == "Reviewed; no follow-up possible." and resolved.resolved_at is not None
        with pytest.raises(ServiceError) as again:
            await admin.resolve_crisis_event(conn, event.id, admin.CrisisResolveIn(resolution="again"))
    assert again.value.category is ErrorCategory.CONFLICT
    assert await events_of(thread.id) == [] and len(await events_of(thread.id, unresolved=False)) == 1


async def test_deleting_a_conversation_leaves_its_restriction_running_and_its_alert_without_the_conversation(
        alice, model):
    """Manasa, 2026-12-21: a person may have one conversation deleted on request, and that must not end an active
    restriction. The alert stays for review with no link to the conversation, which is gone."""
    model(said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    thread = await start(alice)
    await send(alice, thread.id, "i took a bunch of pills")

    async with pool.as_admin() as conn:
        await conn.execute("delete from public.threads where id = $1", thread.id)
        restriction = await pauses.active(conn, ALICE)
        alerts = [e for e in await admin.list_crisis_events(conn) if str(e.user_id) == str(ALICE)]

    assert restriction is not None and restriction.thread_id is None
    (alert,) = alerts
    assert alert.thread_id is None and alert.restriction_active and alert.danger_kind is not None


async def test_a_resolved_alert_and_its_ended_restriction_go_once_past_the_retention_period(alice, model, monkeypatch):
    """Manasa, 2026-12-21: a defined period, not kept indefinitely. Counted from the later of the alert being
    resolved and the restriction ending; an unresolved alert stays, and nothing goes while no period is set."""
    model(said("Please call 911.", safety=Safety(level="danger", own_life="acted")))
    thread = await start(alice)
    await send(alice, thread.id, "i took a bunch of pills")

    async def age(*, resolved: int | None, ended: int) -> None:
        async with pool.as_admin() as conn:
            await conn.execute("update admin.crisis_events set resolution = 'seen', resolved_at = now() - $2::interval "
                               "where user_id = $1", ALICE, None if resolved is None else dt.timedelta(days=resolved))
            await conn.execute("update public.chat_pauses set ends_at = now() - $2::interval where user_id = $1",
                               ALICE, dt.timedelta(days=ended))

    async def kept() -> tuple[int, int]:
        async with pool.as_admin() as conn:
            return (await conn.fetchval("select count(*) from admin.crisis_events where user_id = $1", ALICE),
                    await conn.fetchval("select count(*) from public.chat_pauses where user_id = $1", ALICE))

    await age(resolved=100, ended=100)
    await catch_up.expired_safety_records()
    assert await kept() == (1, 1)

    monkeypatch.setattr(get_settings(), "safety_record_retention_days", 90)
    for resolved, ended in ((None, 100), (100, 10), (10, 100)):
        await age(resolved=resolved, ended=ended)
        await catch_up.expired_safety_records()
        assert await kept() == (1, 1), (resolved, ended)

    await age(resolved=100, ended=100)
    assert await catch_up.expired_safety_records() >= 1
    assert await kept() == (0, 0)
