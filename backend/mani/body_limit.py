# ABOUTME: Refuses a request whose body is past the ceiling, before the route or a form parser has taken it in.
# ABOUTME: An upload's file part has no size limit of its own in Starlette, so the ceiling is on the whole body.

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from mani.errors import ErrorCategory, ServiceError

# Vercel's request body limit, which stt.MAX_AUDIO_BYTES is sized to fit under; a host that sets none gets the same.
MAX_BODY_BYTES = 4_500_000


class BodyLimit:
    """Counts a request's body as it arrives and fails the read once it passes the ceiling, or at the first read when
    the request declares more."""

    def __init__(self, app: ASGIApp, max_bytes: int = MAX_BODY_BYTES) -> None:
        self.app, self.max_bytes = app, max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        declared = Headers(scope=scope).get("content-length", "")
        received = int(declared) if declared.isdigit() else 0

        async def counted() -> Message:
            nonlocal received
            if received > self.max_bytes:
                raise _too_large(received)
            message = await receive()
            if message["type"] == "http.request" and not declared.isdigit():
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    raise _too_large(received)
            return message

        await self.app(scope, counted, send)


def _too_large(size: int) -> ServiceError:
    return ServiceError(f"request body too large: {size} bytes or more", ErrorCategory.INVALID_REQUEST,
                        user_message="That is too large to send. Please try something shorter.")
