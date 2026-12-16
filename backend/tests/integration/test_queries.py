# ABOUTME: Exercises the query layer against a live database, as a real user would be.
# ABOUTME: Covers the composed turn read, the batched write, and the old leak's shape.

import datetime as dt
import time
import uuid
from decimal import Decimal

import asyncpg
import pytest

from mani.auth.jwt import Claims
from mani.chat import facts, pause, turn as chat_turn
from mani.chat.techniques import Registry
from mani.config import get_settings
from mani.db import config_tables, llm_calls, messages, pauses, profiles, summaries, threads
from mani.models.rows import (
    Prompt,
    TechniqueOutcome,
    TechniqueState,
    TechniqueTried,
)
from mani.prompts.cache import REQUIRED_PROMPTS, Config
from tests.integration.cleanup import remove_test_users

ALICE = uuid.UUID("a0000000-0000-4000-8000-0000000000c1")
BOB = uuid.UUID("a0000000-0000-4000-8000-0000000000c2")


def claims_for(user_id: uuid.UUID) -> Claims:
    return Claims(sub=str(user_id), raw={"sub": str(user_id), "role": "authenticated"})


async def reachable() -> bool:
    try:
        conn = await asyncpg.connect(get_settings().database_url, timeout=3)
    except (OSError, asyncpg.PostgresError):
        return False
    await conn.close()
    return True


@pytest.fixture
async def users():
    if not await reachable():
        pytest.skip("no database reachable; run `supabase start`")
    from mani.db import pool

    await pool.open_pool()
    async with pool.as_admin() as conn:
        await remove_test_users(conn, ALICE, BOB)
        await conn.execute(
            "insert into auth.users (id, email) values ($1,'c1@t.test'),($2,'c2@t.test')",
            ALICE, BOB)
    try:
        yield
    finally:
        async with pool.as_admin() as conn:
            await remove_test_users(conn, ALICE, BOB)
        await pool.close_pool()


@pytest.fixture
async def alice(users):
    from mani.db import pool

    async with pool.as_user(claims_for(ALICE)) as conn:
        yield conn


async def test_a_thread_round_trips(alice):
    thread = await threads.create(alice, ALICE, title="First")
    await messages.create_pair(alice, thread.id, "I had a hard day", "That sounds heavy.")
    assert await threads.get(alice, thread.id, ALICE) is not None
    page = await threads.list_for_user(alice, ALICE)
    assert [t.id for t in page.threads] == [thread.id]


async def test_a_thread_with_only_a_greeting_or_a_style_tap_is_not_listed(alice):
    """A conversation counts once they have written in it: Mani's opening line and a style button do not."""
    thread = await chat_turn.start_thread(alice, claims_for(ALICE))
    assert (await threads.list_for_user(alice, ALICE)).threads == []
    assert await threads.most_recent(alice, ALICE) is None

    await messages.create_pair(
        alice, thread.id, "Reflective", "Okay. What is on your mind?", selected_prompt="Reflective")
    assert (await threads.list_for_user(alice, ALICE)).threads == []
    assert await threads.most_recent(alice, ALICE) is None

    await messages.create_pair(alice, thread.id, "I had a hard day", "That sounds heavy.")
    assert [t.id for t in (await threads.list_for_user(alice, ALICE)).threads] == [thread.id]
    assert (await threads.most_recent(alice, ALICE)).id == thread.id


async def test_the_admin_list_leaves_out_threads_nobody_has_written_in(users):
    """The admin list is one connection here: a user-scoped fixture's open transaction is invisible to a second."""
    from mani.db import admin_threads, pool

    insert = (
        "insert into public.messages (thread_id, user_id, role, content, selected_prompt) "
        "values ($1, $2, 'user', $3, $4)"
    )
    async with pool.as_admin() as conn:
        thread = await threads.create(conn, ALICE)
        await conn.execute(insert, thread.id, ALICE, "Reflective", "Reflective")
        assert (await admin_threads.list_all(conn, search=str(ALICE))).threads == []

        await conn.execute(insert, thread.id, ALICE, "I had a hard day", None)
        listed = await admin_threads.list_all(conn, search=str(ALICE))
    assert [t.id for t in listed.threads] == [thread.id]


async def test_start_thread_always_creates(alice):
    first = await chat_turn.start_thread(alice, claims_for(ALICE))
    second = await chat_turn.start_thread(alice, claims_for(ALICE))
    assert first.id != second.id


async def test_a_soft_deleted_thread_disappears_from_listings(alice):
    thread = await threads.create(alice, ALICE)
    await messages.create_pair(alice, thread.id, "I had a hard day", "That sounds heavy.")
    assert [t.id for t in (await threads.list_for_user(alice, ALICE)).threads] == [thread.id]
    assert await threads.soft_delete(alice, thread.id, ALICE) is True
    assert await threads.get(alice, thread.id, ALICE) is None
    assert await threads.list_for_user(alice, ALICE) == threads.Page([], None)


async def test_a_turn_writes_both_sides_and_is_idempotent(alice):
    thread = await threads.create(alice, ALICE)
    client_id = uuid.uuid4()

    first = await messages.create_pair(
        alice, thread.id, "I had a hard day", "That sounds heavy.",
        prompt_options=[{"label": "Tell me more"}], client_message_id=client_id)
    assert first.was_duplicate is False

    again = await messages.create_pair(
        alice, thread.id, "I had a hard day", "a different reply",
        client_message_id=client_id)
    assert again.was_duplicate is True
    assert again.user_message_id == first.user_message_id

    history = (await messages.for_context(alice, thread.id, ALICE, budget_chars=get_settings().context_budget_chars)).messages
    assert [m.role for m in history] == ["user", "mani"]
    assert history[1].prompt_options == [{"label": "Tell me more"}]


async def test_the_idempotency_lookup_is_user_scoped(alice, users):
    """A guessed client id must not surface someone else's message."""
    from mani.db import pool

    thread = await threads.create(alice, ALICE)
    client_id = uuid.uuid4()
    await messages.create_pair(alice, thread.id, "private", "reply",
                               client_message_id=client_id)

    async with pool.as_user(claims_for(BOB)) as bob:
        assert await messages.find_by_client_id(bob, BOB, client_id) is None


async def test_listing_another_users_thread_returns_nothing(alice, users):
    """The previous system's live defect, from the query layer's side."""
    from mani.db import pool

    thread = await threads.create(alice, ALICE)
    await messages.create_pair(alice, thread.id, "something private", "reply")

    async with pool.as_user(claims_for(BOB)) as bob:
        page = await messages.list_for_thread(bob, thread.id, BOB)
    assert page.messages == []


async def test_a_greeting_cannot_be_used_to_forge_later_turns(alice):
    thread = await threads.create(alice, ALICE)
    await messages.create_greeting(alice, thread.id, "Hi. It's Mani.")

    with pytest.raises(asyncpg.PostgresError):
        await messages.create_greeting(alice, thread.id, "and another thing")


async def test_the_composed_read_returns_the_whole_turn(alice):
    thread = await threads.create(alice, ALICE)
    await profiles.upsert(alice, ALICE, nickname="Al", topics=["anxiety"],
                          support_style="reflective")
    await threads.apply(alice, thread.id, ALICE, threads.ThreadUpdates(
        technique=TechniqueState(
            thread_id=thread.id, framework_id="abcde",
            outcome=TechniqueOutcome.OFFERED, phase="offering", at_message_count=2),
    ))
    await summaries.upsert(
        alice, thread.id, ALICE, summary="Talked about work.",
        techniques_tried=[TechniqueTried(name="abcde", helpful=True)],
        summarized_through_message_id=None, summarized_message_count=2)

    ctx = await threads.load_turn_context(alice, thread.id, ALICE)
    assert ctx is not None
    assert ctx.profile.nickname == "Al"
    assert ctx.profile.support_style == "reflective"
    assert ctx.technique.framework_id == "abcde"
    assert ctx.technique.outcome == TechniqueOutcome.OFFERED
    assert ctx.summary.summary == "Talked about work."
    assert ctx.summary.techniques_tried[0].name == "abcde"


async def test_a_conversation_style_survives_the_round_trip(alice):
    """The only thing that catches a missing column grant. `grant update (...)` in 001 is
    column-scoped, so a new column inherits nothing and fails at runtime with 42501 -
    taking the whole turn's transaction with it, message pair included."""
    from mani.models.rows import SupportStyle

    thread = await threads.create(alice, ALICE)
    assert thread.conversation_style is None

    await threads.apply(
        alice, thread.id, ALICE,
        threads.ThreadUpdates(conversation_style=SupportStyle.DIRECTIVE),
    )

    reread = await threads.get(alice, thread.id, ALICE)
    assert reread.conversation_style is SupportStyle.DIRECTIVE

    ctx = await threads.load_turn_context(alice, thread.id, ALICE)
    assert ctx.thread.conversation_style is SupportStyle.DIRECTIVE


async def test_the_composed_read_refuses_another_users_thread(alice, users):
    from mani.db import pool

    thread = await threads.create(alice, ALICE)
    async with pool.as_user(claims_for(BOB)) as bob:
        assert await threads.load_turn_context(bob, thread.id, BOB) is None


async def test_a_turn_keeps_its_halves_in_order(alice):
    """now() is fixed per transaction, so both halves of a pair would share a timestamp
    and their order would be undefined. The previous project shipped that, hit it, and
    patched it by adding a millisecond to Mani's row."""
    thread = await threads.create(alice, ALICE)
    for n in range(5):
        await messages.create_pair(alice, thread.id, f"user {n}", f"mani {n}")

    history = (await messages.for_context(alice, thread.id, ALICE, budget_chars=get_settings().context_budget_chars)).messages
    assert [m.content for m in history] == [
        c for n in range(5) for c in (f"user {n}", f"mani {n}")
    ]


async def test_an_empty_update_touches_nothing(alice):
    thread = await threads.create(alice, ALICE)
    await threads.apply(alice, thread.id, ALICE, threads.ThreadUpdates())
    ctx = await threads.load_turn_context(alice, thread.id, ALICE)
    assert ctx.technique is None


async def test_a_crisis_is_recorded_with_its_reason(alice):
    thread = await threads.create(alice, ALICE)
    event_id = await threads.mark_crisis(alice, thread.id, "expressed suicidal ideation")

    refreshed = await threads.get(alice, thread.id, ALICE)
    assert refreshed.crisis_detected is True

    # A user cannot read admin.crisis_events, which is the point - so step out of the
    # role to check the row landed. Same connection, because the fixture's transaction
    # has not committed and another connection would not see it yet.
    await alice.execute("reset role")
    row = await alice.fetchrow(
        "select reason, detected_at from admin.crisis_events where id = $1", event_id)
    assert row["reason"] == "expressed suicidal ideation"
    assert row["detected_at"] is not None


async def test_the_summary_checkpoint_must_be_a_real_message(alice):
    """A foreign key refuses the id-namespace confusion the previous version had."""
    thread = await threads.create(alice, ALICE)
    with pytest.raises(asyncpg.PostgresError):
        await summaries.upsert(
            alice, thread.id, ALICE, summary="x", techniques_tried=[],
            summarized_through_message_id=uuid.uuid4(),  # not a message id
            summarized_message_count=1)


async def test_config_tables_are_readable_and_seeded(users):
    from mani.db import pool

    async with pool.as_admin() as conn:
        prompts = await config_tables.list_active_prompts(conn)
        frameworks = await config_tables.list_active_frameworks(conn)

    # The turn's prompts (the core, each style and the phases); the framework guide is generated from the registry,
    # and the retired prompts are switched off by the seed.
    names = {p.name for p in prompts}
    assert set(REQUIRED_PROMPTS) <= names
    assert not names & {"voice", "conversation", "framework", "moments", "mani_base", "framework_index"}
    # ABCDE and Thought Reframe are offered; the others are paused, not removed.
    assert {f.id for f in frameworks} == {"abcde", "thought_reframe"}
    assert all(f.phases[0] == "offering" for f in frameworks)


async def test_daily_practice_holds_its_rotation_in_order_and_the_library_still_lists_everything(alice):
    """Home's Daily Practice is the exercises given a place in the rotation, in that order; the Library keeps them;
    and clearing an exercise's place takes it out of the rotation."""
    from mani.db import exercises, pool

    async with pool.as_admin() as conn:
        second, first, shelf = [
            await conn.fetchval(
                "insert into admin.exercises (title, category, audio_path, daily_practice_position)"
                " values ($1, $2, $3, $4) returning id",
                title, category, f"test-{title}.mp3", position,
            )
            # Titles and topics that sort against the rotation, so only the positions can give its order.
            for title, category, position in (("A second", "Anxiety", 2), ("Z first", "Stress", 1), ("Shelf", "Burnout", None))
        ]
    try:
        everything = {e.id for e in await exercises.list_active(alice)}
        rotation = [e.id for e in await exercises.list_active(alice, daily_practice=True) if e.id in {first, second, shelf}]
        assert {first, second, shelf} <= everything
        assert rotation == [first, second]

        async with pool.as_admin() as conn:
            await exercises.update(conn, first, exercises.ExerciseInput(daily_practice_position=None))
        rotation = [e.id for e in await exercises.list_active(alice, daily_practice=True) if e.id in {first, second, shelf}]
        assert rotation == [second]
    finally:
        async with pool.as_admin() as conn:
            await conn.execute(
                "delete from admin.exercises where id = any($1::uuid[])", [first, second, shelf]
            )


async def test_a_model_call_is_recorded_with_its_cost(users):
    from mani.db import pool

    async with pool.as_admin() as conn:
        call_id = await llm_calls.record(
            conn, purpose=llm_calls.Purpose.CHAT, model="google/gemini-3-flash-preview",
            outcome=llm_calls.Outcome.OK, latency_ms=4200, user_id=ALICE,
            usage=llm_calls.Usage(input_tokens=8230, output_tokens=385, reasoning_tokens=300, cost_usd=0.00184215),
            generation_id="gen-1760400000-abc")
        row = await conn.fetchrow(
            "select input_tokens, reasoning_tokens, cost_usd, generation_id from admin.llm_calls where id = $1",
            call_id,
        )

    assert (row["input_tokens"], row["reasoning_tokens"]) == (8230, 300)
    assert row["cost_usd"] == Decimal("0.00184215"), "the billed cost is kept to the digit OpenRouter sent"
    assert row["generation_id"] == "gen-1760400000-abc"


async def test_threads_needing_summary_lists_across_users(users):
    """The cron reconciliation pass is cross-user, so this is an admin-only read: threads
    whose message count has outrun their last summary by the same threshold the per-turn
    trigger uses. Everything runs on one admin connection - a user-scoped fixture holds its
    own open transaction, invisible to a second connection until the test tears down."""
    from mani.db import pool, summaries

    async with pool.as_admin() as conn:
        thread_a = await threads.create(conn, ALICE)
        thread_b = await threads.create(conn, BOB)
        for thread, user in ((thread_a, ALICE), (thread_b, BOB)):
            await conn.execute(
                "insert into public.messages (thread_id, user_id, role, content) values ($1, $2, 'user', $3)",
                thread.id, user, "a message longer than the budget",
            )
        await conn.execute(
            "update public.threads set message_count = 25 where id = any($1)",
            [thread_a.id, thread_b.id],
        )
        await summaries.upsert(
            conn, thread_b.id, BOB, summary="already caught up",
            techniques_tried=[], summarized_through_message_id=None,
            summarized_message_count=24,
        )
        # Lagging too, but quiet longer than the catch-up keeps trying: one that keeps failing is not paid for forever.
        thread_c = await threads.create(conn, BOB)
        await conn.execute(
            "insert into public.messages (thread_id, user_id, role, content) values ($1, $2, 'user', $3)",
            thread_c.id, BOB, "a message longer than the budget",
        )
        await conn.execute(
            "update public.threads set message_count = 25, last_message_at = now() - interval '3 days' where id = $1",
            thread_c.id,
        )
        # A large limit: this local database carries threads from other test runs already
        # past the threshold, and the point here is inclusion/exclusion, not the limit. Both
        # threads are past a tiny budget; only the one whose summary lags a block is due.
        due = await summaries.due_for_summary(
            conn, budget_chars=10, block=20, limit=10_000,
            active_since=dt.datetime.now(dt.UTC) - dt.timedelta(days=1),
        )

    ids = {(row["thread_id"], row["user_id"]) for row in due}
    assert (thread_a.id, ALICE) in ids
    assert (thread_b.id, BOB) not in ids
    assert (thread_c.id, BOB) not in ids


async def test_the_model_sees_the_whole_thread_until_the_budget_then_loses_whole_blocks(alice):
    """2026-10-13: within the budget nothing is left out, so what they said early is still there when
    a later stage needs it; past it the oldest messages go a block at a time, so what is shown stays
    the same between drops."""
    thread = await threads.create(alice, ALICE)
    for n in range(30):
        await messages.create_pair(alice, thread.id, f"user {n:02d} " + "x" * 90, f"mani {n:02d} " + "y" * 90)
    whole = await messages.for_context(alice, thread.id, ALICE, budget_chars=1_000_000)
    assert whole.dropped == 0 and whole.messages[0].content.startswith("user 00")
    tight = await messages.for_context(alice, thread.id, ALICE, budget_chars=4_000)
    assert tight.dropped % messages.CONTEXT_DROP_BLOCK == 0 and tight.dropped > 0
    assert sum(len(m.content) for m in tight.messages) <= 4_000
    assert len(tight.messages) + tight.dropped == len(whole.messages)


async def test_a_pause_is_active_until_it_ends(alice):
    thread = await threads.create(alice, ALICE)
    assert await pauses.active(alice, ALICE) is None

    # now() is fixed inside the fixture's transaction, so a pause of no minutes ends the moment it starts.
    await pauses.start(alice, ALICE, thread.id, 0, "plan", emergency=False)
    assert await pauses.active(alice, ALICE) is None

    started = await pauses.start(alice, ALICE, thread.id, 30, "plan", emergency=False)
    found = await pauses.active(alice, ALICE)
    assert found is not None and found.id == started.id and found.checked_at is None

    await pauses.mark_checked(alice, started.id)
    assert (await pauses.active(alice, ALICE)).checked_at is not None


async def test_the_active_pause_is_the_users_own_and_the_latest(alice):
    thread = await threads.create(alice, ALICE)
    older = await pauses.start(alice, ALICE, thread.id, 30, "plan", emergency=False)
    newer = await pauses.start(alice, ALICE, thread.id, 30, "plan", emergency=False)
    # now() is fixed inside the fixture's transaction, so set the order explicitly.
    await alice.execute(
        "update public.chat_pauses set started_at = now() - interval '10 minutes' where id = $1",
        older.id)
    assert (await pauses.active(alice, ALICE)).id == newer.id

    # Another person's pause is invisible to the first, and the first has none of their own after theirs ends.
    await alice.execute("reset role")
    await alice.execute(
        "insert into public.chat_pauses (user_id, thread_id, ends_at) "
        "select $1, id, now() + interval '1 hour' from public.threads where user_id = $2 limit 1",
        BOB, ALICE)
    await alice.execute("delete from public.chat_pauses where user_id = $1", ALICE)
    assert await pauses.active(alice, ALICE) is None


async def test_a_new_chat_carries_nothing_from_an_earlier_one_not_even_its_pause(alice):
    """Each chat stands alone, even when the person comes back with the same issue (muhammad, 2026-11-18). Only the
    reassessment a pause owes crosses to a new conversation, with the danger it rested on and never their words (the
    client's V2 safety protocol, Part Two 3)."""
    earlier = await threads.create(alice, ALICE)
    await messages.create_pair(alice, earlier.id, "my flatmate never cleans and i'm so done", "That sounds tiring.")
    # A pause of no minutes ends the moment it starts.
    ended = await pauses.start(alice, ALICE, earlier.id, 0, "plan", emergency=False)

    later = await threads.create(alice, ALICE)
    ctx = await threads.load_turn_context(alice, later.id, ALICE)
    prompts = {name: Prompt(id=uuid.uuid4(), name=name, content=name.upper()) for name in REQUIRED_PROMPTS}
    system = facts.system_prompt(Config(prompts=prompts, registry=Registry([]), loaded_at=time.monotonic()),
                                 ctx, summary_due=False, style="supportive", phase="understand",
                                 may_offer=False)

    assert "flatmate" not in system.lower()
    assert pause.return_check(ctx) == pause.ReturnCheck(ended.id, "plan")
