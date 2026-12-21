# ABOUTME: Request and response bodies - the contract web/ and mobile/ generate types from.
# ABOUTME: Nothing here carries a user id: identity comes from the token, never the body.

from __future__ import annotations

import datetime as dt
import uuid
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from mani.llm.schema import SmartPrompt
from mani.models.rows import MessageRole, SupportStyle
from mani.text import EMPTY_MESSAGE, clean_message


class ThreadOut(BaseModel):
    id: uuid.UUID
    title: str | None = None
    message_count: int = 0
    crisis_detected: bool = False
    created_at: dt.datetime
    last_message_at: dt.datetime
    # How Mani speaks in this conversation. Null means the profile's support_style
    # stands as the default.
    conversation_style: SupportStyle | None = None


class ThreadListOut(BaseModel):
    threads: list[ThreadOut]
    next_cursor: str | None = None


class MessageOut(BaseModel):
    id: uuid.UUID
    thread_id: uuid.UUID
    role: MessageRole
    content: str
    prompts: list[SmartPrompt] = Field(default_factory=list)
    selected_prompt: str | None = None
    created_at: dt.datetime


class MessageListOut(BaseModel):
    messages: list[MessageOut]
    next_cursor: str | None = None


# Text past this many characters is not cleaned: it goes on as typed and fails its field's length limit, so a body of
# any size never costs the work of cleaning it. Four times the longest field leaves room for invisible padding.
MAX_TYPED = 16_000


def _visible_text(value: Any) -> Any:
    """What the person typed with invisible characters and stray spaces removed; nothing left is an empty message."""
    if not isinstance(value, str) or len(value) > MAX_TYPED:
        return value
    cleaned = clean_message(value)
    if not cleaned:
        raise ValueError(EMPTY_MESSAGE)
    return cleaned


class SendMessageIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1, max_length=4000)

    _visible = field_validator("content", mode="before")(_visible_text)
    # Supplied by the client so a retried send returns the original reply instead of
    # paying for a second one. It identifies the request, not the person.
    client_message_id: uuid.UUID | None = None


class ThreadStartIn(SendMessageIn):
    """The person's first message, which creates the conversation it opens. `style` is the one they tapped on the
    opening, if they did."""

    style: SupportStyle | None = None


class EditMessageIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str = Field(min_length=1, max_length=4000)

    _visible = field_validator("content", mode="before")(_visible_text)


class TurnOut(BaseModel):
    id: uuid.UUID | None = None
    content: str
    created_at: dt.datetime | None = None
    prompts: list[SmartPrompt] = Field(default_factory=list)
    title: str | None = None
    crisis_detected: bool = False
    # When the chat's pause began and until when it runs, set only on the turn that pauses it.
    paused_from: dt.datetime | None = None
    paused_until: dt.datetime | None = None
    # The safety pop-up this reply brings: "restricted" when the chat is paused, "support" when help is shown and the
    # chat goes on; null when it brings none. `safety_lead` is the number the pop-up leads with, "911" or "988".
    safety_screen: Literal["restricted", "support"] | None = None
    safety_lead: Literal["911", "988"] | None = None
    was_duplicate: bool = False
    # Null unless the account is under test review: the conversation's record after this turn (Mani's notes, the frameworks declined
    # or finished, the safety keys the pause rules read).
    understanding: dict[str, Any] | None = None
    # Null unless the account is under test review: what code decided this turn and why (admin.turn_traces), never their words.
    trace: dict[str, Any] | None = None
    # True when the turn left the summary for after its reply: once the reply is shown, the app posts to
    # /v1/threads/{thread_id}/messages/{id}/follow-up, so the work runs to the end.
    follow_up_pending: bool = False


class FollowUpOut(BaseModel):
    """What the work after a reply did. `read` is always false and `understanding` always null: only the summary
    runs after a reply."""

    read: bool
    summarized: bool
    # A part failed and still waits: asking again runs only that part.
    pending: bool = False
    understanding: dict[str, Any] | None = None


class StyleOption(BaseModel):
    label: str
    style: SupportStyle


class OpeningOut(BaseModel):
    """What a conversation opens with, read before anything is written: the greeting, the styles to choose from, and
    what Mani says once each is chosen."""

    greeting: str
    style_options: list[StyleOption]
    # Keyed by style.
    openers: dict[str, str]
    # When the pause running now began and ends; null when chat is open.
    chat_paused_from: dt.datetime | None = None
    chat_paused_until: dt.datetime | None = None
    # The number the pause's pop-up leads with, "911" or "988"; null when no pause runs or it kept no kind.
    chat_paused_lead: Literal["911", "988"] | None = None


class ThreadStartedOut(BaseModel):
    """The conversation a first message created, and Mani's reply to it."""

    thread: ThreadOut
    turn: TurnOut


class CurrentOut(BaseModel):
    """The conversation to show on opening the app, with its latest messages; no thread when they have not written yet."""

    thread: ThreadOut | None = None
    messages: list[MessageOut] = Field(default_factory=list)


# Two onboarding answers kept on the profile and read by no prompt: "How are you feeling now?" and how the person
# comes to MANI. The database holds the same lists (profiles_feeling_known, profiles_membership_access_known).
Feeling = Literal["calm", "hopeful", "stressed", "worried", "overwhelmed", "frustrated", "drained", "unsure"]
MembershipAccess = Literal["individual", "employer"]
# The ages onboarding offers; profiles_age_bracket_known holds the database to the same set.
AgeBracket = Literal["under18", "18-24", "25-34", "35-44", "45-54", "55-64", "65+"]


class ProfileIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nickname: str | None = Field(default=None, max_length=40)
    # Interpolated into the system prompt on every turn, so bounded like nickname is.
    # profiles_topics_bounded holds the database to the same count.
    topics: list[Annotated[str, Field(min_length=1, max_length=60)]] | None = Field(
        default=None, max_length=10
    )
    support_style: SupportStyle | None = None
    age_bracket: AgeBracket | None = None
    feeling: Feeling | None = None
    membership_access: MembershipAccess | None = None


class ProfileOut(BaseModel):
    nickname: str | None = None
    topics: list[str] = Field(default_factory=list)
    support_style: SupportStyle | None = None
    age_bracket: str | None = None
    feeling: Feeling | None = None
    membership_access: MembershipAccess | None = None
    # When the pause running now began and ends; null when chat is open.
    chat_paused_from: dt.datetime | None = None
    chat_paused_until: dt.datetime | None = None
    # The number the pause's pop-up leads with, "911" or "988"; null when no pause runs or it kept no kind.
    chat_paused_lead: Literal["911", "988"] | None = None
    # Whether any conversation of theirs holds a message, so Home greets them as returning from its first frame.
    has_chatted: bool = False


FeedbackRating = Literal["up", "down"]


class FeedbackOut(BaseModel):
    """The person's 👍 or 👎, with the reason they gave, if any."""

    rating: FeedbackRating
    reason: str | None = None
    updated_at: dt.datetime


def _optional_text(value: Any) -> Any:
    """What the person typed, cleaned as a message is; nothing left means they wrote nothing."""
    if not isinstance(value, str) or len(value) > MAX_TYPED:
        return value
    return clean_message(value) or None


class FeedbackIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rating: FeedbackRating
    # Measured after cleaning, so invisible padding does not count against it.
    reason: str | None = Field(default=None, max_length=1000)

    _visible = field_validator("reason", mode="before")(_optional_text)


class ExerciseOut(BaseModel):
    """The catalog entry as a client sees it: a signed link, not a storage path."""

    id: uuid.UUID
    title: str
    subtitle: str | None = None
    description: str = ""
    type: str | None = None
    category: str
    # Set when a topic lists this exercise from another topic: the subcategory it is shown under there.
    subcategory: str | None = None
    # Rounded to the nearest 30 seconds (0.5 minutes), the length the apps show.
    duration_minutes: float | None = None
    display_order: int = 0
    # Its place in Home's Daily Practice rotation, 1 first; null when it is not in the rotation.
    daily_practice_position: int | None = None
    framework_id: str | None = None
    # False for an item the client has not recorded yet: shown as coming soon, with no audio_url.
    recorded: bool
    audio_url: str | None = None
    # The caller's own rating of this exercise; null while they have not rated it.
    feedback: FeedbackOut | None = None


class TopicOut(BaseModel):
    """A library topic; its id is the `category` its exercises carry."""

    id: str
    title: str
    blurb: str = ""
    display_order: int = 0
    # How many recorded exercises the topic lists, those it collects from other topics included; 0 shows "Coming soon".
    recorded_count: int = 0


class UploadUrlIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    filename: str = Field(min_length=1, max_length=200)
    content_type: Literal["audio/mpeg"]


class UploadUrlOut(BaseModel):
    """Where the browser PUTs the file (with Content-Type audio/mpeg), and the audio_path the exercise then holds."""

    path: str
    upload_url: str


class PromptOut(BaseModel):
    id: uuid.UUID
    name: str
    description: str = ""
    content: str
    version: int
    model_id: str | None = None
    model_parameters: dict = Field(default_factory=dict)
    routing: dict = Field(default_factory=dict)
    is_active: bool = True


class PromptIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, max_length=100)
    description: str | None = None
    content: str | None = None
    model_id: str | None = None
    model_parameters: dict | None = None
    routing: dict | None = None
    is_active: bool | None = None
    change_summary: str | None = Field(default=None, max_length=500)


class TranscriptionOut(BaseModel):
    text: str


class CatchUpOut(BaseModel):
    """What one catch-up run did; a count is None for a job stopped at the run's budget."""

    summaries: int | None
    follow_ups: int | None
    expired: int | None
    safety_records: int | None


class PromptVersionOut(BaseModel):
    id: uuid.UUID
    prompt_id: uuid.UUID
    version: int
    content: str
    model_id: str | None = None
    model_parameters: dict = Field(default_factory=dict)
    routing: dict = Field(default_factory=dict)
    change_summary: str | None = None
    created_at: dt.datetime
