# ABOUTME: Speech-to-text - one call to OpenRouter's /audio/transcriptions endpoint.
# ABOUTME: Same key, same base_url as chat - OpenRouter's own endpoint, not a second provider.

from __future__ import annotations

import logging

import openai

from mani.config import Settings, get_settings
from mani.errors import ErrorCategory, ServiceError
from mani.llm import chain
from mani.llm.client import described

logger = logging.getLogger(__name__)

# Keeps a silent recording, a dropped connection, or a stuck mic from hanging the request
# or costing nothing-but-time on a provider that is briefly slow.
TIMEOUT_SECONDS = 30.0

# Under Vercel's 4.5 MB request body limit, with room for the multipart envelope around the file, so a recording
# too long is refused here with our own error shape, before the bytes reach the provider, rather than as Vercel's
# 413 the client cannot branch on. A body past 4.5 MB never reaches this code on Vercel. Four minutes of speech at
# 128 kbps fits.
MAX_AUDIO_BYTES = 4 * 1024 * 1024

_client: openai.AsyncOpenAI | None = None


def _http(settings: Settings) -> openai.AsyncOpenAI:
    global _client
    if _client is None:
        # The OpenAI SDK is the client because OpenRouter speaks that protocol - same as
        # the chat path in mani/llm/chain.py. base_url pointed at OpenRouter, not OpenAI.
        _client = openai.AsyncOpenAI(
            api_key=settings.openrouter_api_key,
            base_url=settings.openrouter_base_url,
            timeout=TIMEOUT_SECONDS,
        )
    return _client


async def close() -> None:
    global _client
    if _client is not None:
        await _client.close()
        _client = None


# Whisper itself has a "translate" task that always outputs English, but it's only
# reachable through OpenAI's separate /v1/audio/translations endpoint - OpenRouter's
# documented /audio/transcriptions takes a `language` hint for transcription accuracy
# only, not a task switch, and returns text in whatever language was spoken (confirmed
# against OpenRouter's own API reference, which lists no translate/task parameter).
# So English-only output is a second, explicit step: one plain chat completion, same
# key and base_url as everything else here, translating whatever Whisper returned.
_TRANSLATE_SYSTEM_PROMPT = (
    "Translate the user's message to English. If it is already in English, return it "
    "exactly as given, unchanged - do not paraphrase or correct it. Return only the "
    "translated text, with no quotes, labels, or commentary."
)


async def _translate_to_english(text: str, settings: Settings) -> str:
    """Best-effort. Falls back to the original transcript rather than failing voice
    input entirely over a translation hiccup - a non-English reply beats none."""
    if not text:
        return text
    model = settings.default_chat_model
    try:
        response = await _http(settings).chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": _TRANSLATE_SYSTEM_PROMPT},
                {"role": "user", "content": text},
            ],
            # What they said is health data: the same providers, data policy and effort as
            # every chat call, not whatever OpenRouter would pick for an unrouted request.
            extra_body=chain.request_body(model, settings),
            **chain.sampling(model, 0, 500),
        )
        translated = response.choices[0].message.content
        return translated.strip() if translated else text
    except Exception as exc:
        # No traceback: this call sent what they said, and a provider's refusal can quote it back.
        logger.warning("translation to English failed, returning original transcript: %s", described(exc))
        return text


async def transcribe(
    audio_bytes: bytes, filename: str, *, settings: Settings | None = None
) -> str:
    """One recording in, its English text out. Raises ServiceError on anything that
    stops the transcription itself; translation failure degrades, it doesn't raise."""
    settings = settings or get_settings()
    if not settings.openrouter_api_key:
        raise ServiceError(
            "OPENROUTER_API_KEY is not set",
            ErrorCategory.CONFIG_ERROR,
            user_message="Voice input is not available right now.",
        )
    if not audio_bytes:
        raise ServiceError(
            "empty audio upload",
            ErrorCategory.INVALID_REQUEST,
            user_message="That recording was empty. Please try again.",
        )
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise ServiceError(
            f"audio upload too large: {len(audio_bytes)} bytes",
            ErrorCategory.INVALID_REQUEST,
            user_message="That recording is too long. Please keep it under a minute.",
        )

    client = _http(settings)
    try:
        result = await client.audio.transcriptions.create(
            model=settings.whisper_model,
            file=(filename, audio_bytes),
            # The recording is what they said: kept by no provider and used for no training.
            extra_body={"provider": settings.data_policy()},
        )
    except openai.RateLimitError as exc:
        raise ServiceError(
            f"transcription provider rate limited: {described(exc)}",
            ErrorCategory.RATE_LIMITED,
            retryable=True,
            user_message="Voice input is busy right now. Please try again in a moment.",
        ) from None
    except openai.APITimeoutError as exc:
        raise ServiceError(
            f"transcription provider timed out: {described(exc)}",
            ErrorCategory.LLM_TIMEOUT,
            retryable=True,
            user_message="That took too long to transcribe. Please try again.",
        ) from exc
    except Exception as exc:
        raise ServiceError(
            f"transcription call failed: {described(exc)}",
            ErrorCategory.LLM_UNAVAILABLE,
            retryable=True,
            user_message="Could not transcribe that. Please try again or type instead.",
        # The cause rides along on the log and the error report, so one that carries the provider's body is dropped.
        ) from (None if isinstance(exc, openai.APIStatusError) else exc)

    transcript = result.text.strip()
    return await _translate_to_english(transcript, settings)
