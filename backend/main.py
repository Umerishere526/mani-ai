# ABOUTME: Builds the FastAPI application - Sentry, the pool, error handling, routers.
# ABOUTME: Run with `fastapi dev main.py` from the backend directory.

import logging
import warnings
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import sentry_sdk
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute

from mani import stt, supabase_service
from mani.body_limit import BodyLimit
from mani.config import get_settings
from mani.db import pool
from mani.errors import ErrorCategory, ServiceError
from mani.text import EMPTY_MESSAGE, TOO_LONG_MESSAGE
from mani.routers import (
    account,
    admin,
    cron,
    crisis,
    documents,
    exercises,
    health,
    messages,
    profile,
    threads,
    transcribe,
)

logger = logging.getLogger(__name__)

# The one third-party warning a chat reply raises, matched as pytest.ini matches it.
PARSED_SERIALIZER_WARNING = r"(?s).*field_name='parsed'"


def error_body(category: ErrorCategory, message: str, retryable: bool, details: dict | None = None) -> dict:
    """The single error shape every client branches on."""
    body = {"category": category, "message": message, "retryable": retryable}
    if details is not None:
        body["details"] = details
    return {"error": body}


def error_response(exc: ServiceError) -> JSONResponse:
    """A ServiceError as the response a client receives: its category's status, its safe sentence."""
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(exc.category, exc.user_message, exc.retryable, exc.details),
    )


def _what_to_fix(errors: list) -> str | None:
    """What to tell the person when the message itself was the problem: nothing to send, or too long."""
    for error in errors:
        if tuple(error.get("loc", ()))[-1:] != ("content",):
            continue
        if error["type"] == "string_too_long":
            return TOO_LONG_MESSAGE
        return EMPTY_MESSAGE
    return None


def operation_id(route: APIRoute) -> str:
    """Name the generated TypeScript client function after the handler.

    FastAPI's default appends the path and method - `start_v1_threads_post` - which
    becomes the function name in the generated client. Route names are unique across
    the routers, and asserted so in the tests.
    """
    return route.name


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    await pool.open_pool()
    try:
        yield
    finally:
        await supabase_service.close()
        await stt.close()
        await pool.close_pool()


def create_app() -> FastAPI:
    settings = get_settings()

    # Without this the root logger sits at WARNING and every logger.info in the service
    # is discarded - including the repair notes and the one-call-per-turn trail.
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    # langchain-openai's structured stream serializes a chunk whose `parsed` field it types as None; pydantic warns on
    # every chat reply, and the warning quotes the reply (`input_value=`). The reply is intact and the cause upstream.
    warnings.filterwarnings("ignore", message=PARSED_SERIALIZER_WARNING, category=UserWarning)

    if settings.sentry_dsn:
        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            environment=settings.environment,
            # Conversation content is special-category health data and must not leave
            # the process attached to an error report: their message is the request body,
            # and transcripts and replies sit in the local variables of the failing frames.
            send_default_pii=False,
            include_local_variables=False,
            max_request_body_size="never",
        )

    app = FastAPI(
        title="Mani",
        version="0.1.0",
        description="Chat orchestration, prompts, exercises and crisis handling.",
        lifespan=lifespan,
        generate_unique_id_function=operation_id,
    )

    app.add_middleware(BodyLimit)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.exception_handler(ServiceError)
    async def service_error_handler(_: Request, exc: ServiceError) -> JSONResponse:
        # The internal message goes to the log; only user_message reaches the client.
        if exc.status_code >= 500 and exc.category is not ErrorCategory.BUSY:
            logger.error("%s: %s", exc.category, exc, exc_info=exc)
        else:
            # An expired token or a missing thread is the client's problem, not an
            # incident. Logging a stack trace for each would bury real faults under
            # routine noise and spend the Sentry quota on it. A request refused as busy
            # is the service shedding load on purpose: under load that is one per refusal.
            logger.warning("%s: %s", exc.category, exc)
        return error_response(exc)

    @app.exception_handler(Exception)
    async def unhandled_error_handler(_: Request, exc: Exception) -> JSONResponse:
        """Give a fault nothing anticipated the same error shape, not Starlette's plain-text 500.

        Starlette re-raises the exception once this response is sent, so Sentry still reports it.
        Only the type is logged beside the traceback: the message of an exception nobody wrote
        could carry anything, and the client is told only the generic sentence.
        """
        logger.error("unhandled %s", type(exc).__name__, exc_info=exc)
        return error_response(ServiceError(f"unhandled {type(exc).__name__}"))

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        _: Request, exc: RequestValidationError
    ) -> JSONResponse:
        """Give a malformed request the same error shape as everything else.

        FastAPI's default returns `{"detail": [...]}`, so a client branching on
        `error.category` silently falls through to its unknown-error path.
        """
        # Only which field failed and how. The rest of a pydantic error carries the
        # rejected value, which for a too-long message is the whole thing the person
        # typed. Nothing else in this service logs conversation content.
        logger.warning(
            "invalid request: %s",
            [(e.get("type"), e.get("loc")) for e in exc.errors()],
        )
        return JSONResponse(
            status_code=422,
            content=error_body(
                ErrorCategory.INVALID_REQUEST,
                _what_to_fix(exc.errors()) or "That request was not valid. Please try again.",
                False,
            ),
        )

    for router in (
        health.router,
        profile.router,
        account.router,
        documents.router,
        threads.router,
        messages.router,
        transcribe.router,
        exercises.router,
        crisis.router,
        admin.router,
        cron.router,
    ):
        app.include_router(router)
    return app


app = create_app()
