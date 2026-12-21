# ABOUTME: Portal endpoints - prompts and versions, the exercise catalog and its ratings, crises, read-only chats.
# ABOUTME: Every route here requires an admin claim on the token and a service-role connection.

import datetime as dt
import uuid

from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field

from mani import storage
from mani.auth.deps import AdminUser
from mani.db import admin_threads, config_tables, exercise_feedback, llm_call_contents, turn_traces
from mani.db import exercises as exercises_db
from mani.db.admin_threads import AdminThread
from mani.db.deps import AdminConn
from mani.db.exercise_feedback import AdminExerciseFeedback
from mani.db.exercises import AdminExercise, ExerciseInput
from mani.errors import ErrorCategory, ServiceError
from mani.models.api import MessageOut, PromptIn, PromptOut, PromptVersionOut, UploadUrlIn, UploadUrlOut
from mani.prompts import cache
from mani.routers.serializers import to_message, to_prompt, to_prompt_version

router = APIRouter(prefix="/v1/admin", tags=["admin"])


class PromptCreateIn(BaseModel):
    name: str
    content: str
    description: str = ""
    model_id: str | None = None
    model_parameters: dict | None = None
    routing: dict | None = None


class AdminThreadListOut(BaseModel):
    threads: list[AdminThread]
    next_cursor: str | None = None


class AdminTranscriptOut(BaseModel):
    thread: AdminThread
    messages: list[MessageOut]
    # Each Mani reply's trace by its message id: what code decided and why, and the model's raw reply while it is
    # kept (admin.turn_traces). Read under the same logged transcript read.
    traces: dict[str, dict] = {}
    # Every model call the conversation made, under the id of the reply each served: its purpose, outcome, cost and
    # time, and what it was sent and answered while that is kept (admin.llm_call_contents).
    calls: dict[str, list[dict]] = {}


class CrisisEventOut(BaseModel):
    """A safety alert: what a restriction rested on and what was done, never the conversation's content (the client's
    V2 safety protocol, Decision 8). An event recorded without the alert fields has them empty."""

    id: uuid.UUID
    # Null once the conversation is deleted: the alert stays for review without it.
    thread_id: uuid.UUID | None = None
    user_id: uuid.UUID
    reason: str
    detected_at: dt.datetime
    # Every event is recorded when a conversation reaches identified danger.
    classification: str = "identified danger"
    # The kind of danger, a chat/danger.Row value; whether it is new, an escalation or continuing.
    danger_kind: str | None = None
    occurrence: str | None = None
    intervention: str | None = None
    resources_displayed: bool = False
    resource_shown: str | None = None
    restricted: bool = False
    # Whether the reassessment after the restriction was done, and whether the restriction still runs.
    reassessed: bool = False
    restriction_active: bool = False
    resolution: str | None = None
    resolved_at: dt.datetime | None = None


class CrisisResolveIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resolution: str = Field(min_length=1, max_length=2000)


_CRISIS_EVENT_COLUMNS = """
       e.id, e.thread_id, e.user_id, e.reason, e.detected_at, e.danger_kind, e.occurrence, e.resource_shown,
       e.restricted, e.resolution, e.resolved_at,
       case when e.restricted then 'restriction' end      as intervention,
       e.resource_shown is not null                       as resources_displayed,
       coalesce(p.checked_at is not null, false)          as reassessed,
       -- A restriction with no fixed period runs until its reassessment is done.
       coalesce(p.ends_at > now() or (p.ends_at <= p.started_at and p.checked_at is null), false)
                                                          as restriction_active
"""


@router.get("/prompts", response_model=list[PromptOut])
async def list_prompts(conn: AdminConn) -> list[PromptOut]:
    return [to_prompt(p) for p in await config_tables.list_all_prompts(conn)]


@router.post("/prompts", response_model=PromptOut, status_code=201)
async def create_prompt(
    user: AdminUser, conn: AdminConn, body: PromptCreateIn
) -> PromptOut:
    prompt = await config_tables.create_prompt(
        conn,
        name=body.name,
        content=body.content,
        description=body.description,
        model_id=body.model_id,
        model_parameters=body.model_parameters,
        routing=body.routing,
        created_by=user.user_id,
    )
    cache.invalidate()
    return to_prompt(prompt)


@router.get("/prompts/{prompt_id}", response_model=PromptOut)
async def get_prompt(conn: AdminConn, prompt_id: uuid.UUID) -> PromptOut:
    prompt = await config_tables.get_prompt_by_id(conn, prompt_id)
    if prompt is None:
        raise ServiceError(
            f"prompt {prompt_id} not found",
            ErrorCategory.NOT_FOUND,
            user_message="That prompt does not exist.",
        )
    return to_prompt(prompt)


@router.patch("/prompts/{prompt_id}", response_model=PromptOut)
async def update_prompt(
    user: AdminUser, conn: AdminConn, prompt_id: uuid.UUID, body: PromptIn
) -> PromptOut:
    """Snapshot then publish, in one transaction.

    If the snapshot cannot be written the edit does not happen. The previous version
    logged a failed snapshot and published regardless, losing the history it existed for.
    """
    changes = body.model_dump(exclude_none=True, exclude={"change_summary"})
    prompt = await config_tables.update_prompt(
        conn,
        prompt_id,
        changes,
        change_summary=body.change_summary,
        updated_by=user.user_id,
    )
    if prompt is None:
        raise ServiceError(
            f"prompt {prompt_id} not found",
            ErrorCategory.NOT_FOUND,
            user_message="That prompt does not exist.",
        )
    cache.invalidate()
    return to_prompt(prompt)


@router.get("/prompts/{prompt_id}/versions", response_model=list[PromptVersionOut])
async def list_versions(conn: AdminConn, prompt_id: uuid.UUID) -> list[PromptVersionOut]:
    return [to_prompt_version(r) for r in await config_tables.list_prompt_versions(conn, prompt_id)]


@router.get("/exercises", response_model=list[AdminExercise])
async def list_all_exercises(conn: AdminConn) -> list[AdminExercise]:
    return await exercises_db.list_all(conn)


@router.post("/exercises", response_model=AdminExercise, status_code=201)
async def create_exercise(conn: AdminConn, body: ExerciseInput) -> AdminExercise:
    if not body.title or not body.category or not body.audio_path:
        raise ServiceError(
            "an exercise needs a title, a category and an audio path",
            ErrorCategory.CONFIG_ERROR,
            user_message="Title, category and audio path are required.",
        )
    return await exercises_db.create(conn, body)


@router.post("/exercises/upload-url", response_model=UploadUrlOut)
async def create_upload_url(_: AdminUser, body: UploadUrlIn) -> UploadUrlOut:
    """A signed link the portal uploads an exercise's MP3 to directly, so the file never passes through the API."""
    path = storage.audio_path_for(body.filename)
    return UploadUrlOut(path=path, upload_url=await storage.signed_upload_url(path))


@router.patch("/exercises/{exercise_id}", response_model=AdminExercise)
async def update_exercise(
    conn: AdminConn, exercise_id: uuid.UUID, body: ExerciseInput
) -> AdminExercise:
    exercise = await exercises_db.update(conn, exercise_id, body)
    if exercise is None:
        raise ServiceError(
            f"exercise {exercise_id} not found",
            ErrorCategory.NOT_FOUND,
            user_message="That exercise does not exist.",
        )
    return exercise


@router.delete("/exercises/{exercise_id}", status_code=204)
async def delete_exercise(conn: AdminConn, exercise_id: uuid.UUID) -> None:
    if not await exercises_db.delete(conn, exercise_id):
        raise ServiceError(
            f"exercise {exercise_id} not found",
            ErrorCategory.NOT_FOUND,
            user_message="That exercise does not exist.",
        )


@router.get("/exercise-feedback", response_model=list[AdminExerciseFeedback])
async def list_exercise_feedback(
    conn: AdminConn,
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=exercise_feedback.DEFAULT_PAGE, ge=1, le=exercise_feedback.MAX_PAGE),
) -> list[AdminExerciseFeedback]:
    """Every person's 👍/👎 on library exercises, the most recently changed first, filtered by part of an email."""
    return await exercise_feedback.list_all(conn, search, limit)


@router.get("/crisis-events", response_model=list[CrisisEventOut])
async def list_crisis_events(conn: AdminConn, unresolved: bool = True) -> list[CrisisEventOut]:
    """Flagged conversations, newest first.

    The table this reads replaced a boolean on the thread that overwrote itself, so a
    second crisis erased the first and there was nothing to review.
    """
    rows = await conn.fetch(
        f"""
        select {_CRISIS_EVENT_COLUMNS}
          from admin.crisis_events e
          left join public.chat_pauses p on p.id = e.pause_id
         where (not $1 or e.resolved_at is null)
         order by e.detected_at desc
         limit 200
        """,
        unresolved,
    )
    return [CrisisEventOut(**dict(r)) for r in rows]


@router.post("/crisis-events/{event_id}/resolve", response_model=CrisisEventOut)
async def resolve_crisis_event(conn: AdminConn, event_id: uuid.UUID, body: CrisisResolveIn) -> CrisisEventOut:
    """Mark a safety alert reviewed, with the admin's note on what was done. Once: a resolved event is not resolved
    again."""
    updated = await conn.fetchval(
        "update admin.crisis_events set resolution = $2, resolved_at = now() "
        "where id = $1 and resolved_at is null returning id",
        event_id, body.resolution.strip(),
    )
    if updated is None:
        exists = await conn.fetchval("select true from admin.crisis_events where id = $1", event_id)
        raise ServiceError(
            f"crisis event {event_id} {'is already resolved' if exists else 'was not found'}",
            ErrorCategory.CONFLICT if exists else ErrorCategory.NOT_FOUND,
            user_message="That event is already resolved." if exists else "That event was not found.",
        )
    row = await conn.fetchrow(
        f"""
        select {_CRISIS_EVENT_COLUMNS}
          from admin.crisis_events e
          left join public.chat_pauses p on p.id = e.pause_id
         where e.id = $1
        """,
        event_id,
    )
    return CrisisEventOut(**dict(row))


@router.get("/threads", response_model=AdminThreadListOut)
async def list_all_threads(
    conn: AdminConn,
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=admin_threads.DEFAULT_PAGE, ge=1, le=admin_threads.MAX_PAGE),
    cursor: dt.datetime | None = None,
) -> AdminThreadListOut:
    """Every person's conversations, most recently active first, without their content: each says which
    purposes it can be opened for, and carries its title only when there is one."""
    page = await admin_threads.list_all(conn, search, limit, cursor)
    return AdminThreadListOut(threads=page.threads, next_cursor=page.next_cursor)


@router.get("/threads/{thread_id}", response_model=AdminTranscriptOut)
async def read_thread(
    user: AdminUser, conn: AdminConn, thread_id: uuid.UUID, purpose: admin_threads.ReadPurpose,
    note: str | None = Query(default=None, max_length=admin_threads.MAX_NOTE),
) -> AdminTranscriptOut:
    """One conversation in full, oldest first, for reading only, and only for a purpose that holds for it
    (admin_threads.ReadPurpose): refused here, whatever the admin pages show.

    Each call is recorded in admin.thread_reads. That is the one write a GET makes here: it
    changes nothing in the conversation, and a transcript must not be readable without it.
    Buttons are never shown live - an admin can read the conversation, not take part in it.
    """
    try:
        found = await admin_threads.read_transcript(conn, thread_id, user.user_id, purpose, note)
    except admin_threads.NotOpen as refused:
        raise ServiceError(
            str(refused), ErrorCategory.FORBIDDEN,
            user_message="That conversation cannot be opened for this purpose.",
        ) from refused
    if found is None:
        raise ServiceError(
            f"thread {thread_id} not found",
            ErrorCategory.NOT_FOUND,
            user_message="That conversation does not exist.",
        )
    thread, messages = found
    return AdminTranscriptOut(
        thread=thread, messages=[to_message(m) for m in messages],
        traces=await turn_traces.for_thread(conn, thread_id),
        calls=llm_call_contents.by_reply(
            await llm_call_contents.calls_for_thread(conn, thread_id),
            [(str(m.id), m.created_at) for m in messages if m.role == "mani"]),
    )
