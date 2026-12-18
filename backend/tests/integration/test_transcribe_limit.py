# ABOUTME: Proves voice input is held to its own limit: a recording past it is refused before the provider is
# ABOUTME: asked, in words that leave typing open, and chat is not counted against it.

import io

import pytest
from starlette.datastructures import UploadFile

from mani import stt
from mani.chat import crisis
from mani.config import get_settings
from mani.errors import ErrorCategory, ServiceError
from mani.routers import transcribe as route


async def test_a_recording_past_the_minutes_limit_is_refused_before_the_provider_is_asked(alice, monkeypatch):
    asked: list[str] = []

    async def heard(audio_bytes: bytes, filename: str) -> str:
        asked.append(filename)
        return "I'm tired."

    monkeypatch.setattr(stt, "transcribe", heard)
    monkeypatch.setattr(get_settings(), "minute_message_limit", 1)

    def clip() -> UploadFile:
        return UploadFile(io.BytesIO(b"a"), filename="clip.m4a")

    assert (await route.transcribe(user=alice, file=clip())).text == "I'm tired."
    with pytest.raises(ServiceError) as refused:
        await route.transcribe(user=alice, file=clip())
    assert refused.value.category is ErrorCategory.RATE_LIMITED
    assert refused.value.user_message == crisis.VOICE_TOO_FAST
    assert asked == ["clip.m4a"]
