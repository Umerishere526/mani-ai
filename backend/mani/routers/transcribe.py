# ABOUTME: Voice input - one audio recording in, its text out. No thread, no history.
# ABOUTME: A client sends the text back through POST /v1/threads/{id}/messages as usual.

from fastapi import APIRouter, UploadFile

from mani import stt
from mani.auth.deps import CurrentUser
from mani.chat import crisis
from mani.config import get_settings
from mani.db import attempts, pool
from mani.errors import ErrorCategory, ServiceError
from mani.models.api import TranscriptionOut

router = APIRouter(prefix="/v1/audio", tags=["audio"])


@router.post("/transcriptions", response_model=TranscriptionOut)
async def transcribe(user: CurrentUser, file: UploadFile) -> TranscriptionOut:
    """Transcribe one recording. Authenticated like every other endpoint, but writes
    nothing to a conversation - the caller still sends the resulting text as an ordinary chat message. Each one is
    two paid calls, so it is counted against the person's limits for voice before the provider is asked."""
    settings = get_settings()
    async with pool.as_user(user) as conn:
        reached = await attempts.reserve(
            conn, user.user_id, attempts.Kind.TRANSCRIPTION, minute_limit=settings.minute_message_limit,
            daily_limit=settings.daily_message_limit)
    if reached is not None:
        raise ServiceError(
            f"user {user.user_id} reached the {reached.value}'s limit of transcriptions", ErrorCategory.RATE_LIMITED,
            retryable=True,
            user_message=crisis.VOICE_DAILY_LIMIT if reached is attempts.Reached.DAY else crisis.VOICE_TOO_FAST)
    # One byte past the ceiling is enough for stt to refuse it; an upload of any size is never held in memory whole.
    audio_bytes = await file.read(stt.MAX_AUDIO_BYTES + 1)
    text = await stt.transcribe(audio_bytes, file.filename or "audio.webm")
    return TranscriptionOut(text=text)
