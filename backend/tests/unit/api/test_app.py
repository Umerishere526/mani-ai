# ABOUTME: Checks the app boots and turns a ServiceError into its HTTP shape.
# ABOUTME: The error contract is what every frontend branches on, so it is asserted here.

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from main import create_app
from mani.db import pool
from mani.errors import ErrorCategory, ServiceError
from mani.prompts import cache


@pytest.fixture
def client() -> TestClient:
    """A fresh app per test, so routes added below do not leak between tests."""
    return TestClient(create_app())


def test_health_reports_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_fails_while_a_prompt_every_turn_needs_is_missing(client, monkeypatch, caplog):
    """A deploy that ran before the seed failed every turn with nothing to show for it before the first message."""
    async def reachable():
        return True

    async def unseeded():
        raise ServiceError("required prompts are missing or inactive: mani_directive", ErrorCategory.CONFIG_ERROR)

    monkeypatch.setattr(pool, "ping", reachable)
    monkeypatch.setattr(cache, "load", unseeded)
    response = client.get("/health/ready")
    assert response.status_code == 503 and response.json() == {"status": "degraded", "database": True, "prompts": False}
    assert "mani_directive" in caplog.text and "mani_directive" not in response.text


def test_a_rejected_message_is_not_written_to_the_log(client, caplog):
    """The rejected value is what the person typed. It must not reach the log."""
    app: FastAPI = client.app
    disclosure = "I have been having thoughts about hurting myself"

    class Body(BaseModel):
        content: str = Field(max_length=10)

    @app.post("/echo")
    def echo(body: Body):  # pragma: no cover - the request never gets this far
        return {}

    with caplog.at_level(logging.WARNING):
        response = client.post("/echo", json={"content": disclosure})

    assert response.status_code == 422
    assert response.json()["error"]["category"] == "invalid_request"
    assert caplog.records, "the rejection was not logged at all"
    assert disclosure not in caplog.text
    # Still diagnostic: which field failed, and how.
    assert "string_too_long" in caplog.text
    assert "content" in caplog.text


def test_service_error_becomes_its_category_status(client):
    app: FastAPI = client.app

    @app.get("/boom")
    def boom():
        raise ServiceError(
            "provider refused the request",
            ErrorCategory.RATE_LIMITED,
            retryable=True,
            user_message="Mani is busy right now. Try again in a moment.",
        )

    response = client.get("/boom")
    assert response.status_code == 429
    assert response.json() == {
        "error": {
            "category": "rate_limited",
            "message": "Mani is busy right now. Try again in a moment.",
            "retryable": True,
        }
    }


def test_a_request_without_a_token_is_401_not_403(client):
    """A client refreshes its session on 401 and gives up on 403. Collapsing the two
    makes an expired token look like a permission failure and signs the person out."""
    response = client.get("/v1/threads")
    assert response.status_code == 401
    assert response.json()["error"]["category"] == "unauthenticated"


def test_a_browser_origin_must_be_listed_to_be_allowed(client):
    """web/ cannot call the API at all until its origin is configured."""
    allowed = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"

    other = client.get("/health", headers={"Origin": "https://not-ours.example"})
    assert "access-control-allow-origin" not in other.headers


def test_a_malformed_request_gets_the_same_error_shape(client):
    """FastAPI's default returns {"detail": [...]}, so a client branching on
    error.category falls through to its unknown-error path on every validation slip."""
    app: FastAPI = client.app

    class Body(BaseModel):
        n: int

    @app.post("/probe")
    def probe(b: Body):
        return {"ok": True}

    response = client.post("/probe", json={"n": "not-a-number"})
    assert response.status_code == 422
    assert response.json()["error"]["category"] == "invalid_request"


def test_a_validation_error_does_not_echo_the_input_back(client):
    """FastAPI's default includes the offending value, which for this service could be
    a fragment of someone's message."""
    app: FastAPI = client.app

    class Body(BaseModel):
        n: int

    @app.post("/echo")
    def echo(b: Body):
        return {"ok": True}

    response = client.post("/echo", json={"n": "i-had-a-hard-day"})
    assert "i-had-a-hard-day" not in response.text


def test_operation_ids_are_unique_and_readable(client):
    """They become the function names in the generated TypeScript client."""
    spec = client.app.openapi()
    ids = [op["operationId"] for path in spec["paths"].values() for op in path.values()]
    assert len(ids) == len(set(ids)), "duplicate operationId breaks client generation"
    assert "send" in ids and "list_threads" in ids


def test_internal_message_is_not_sent_to_the_client(client):
    app: FastAPI = client.app

    @app.get("/leak")
    def leak():
        raise ServiceError("connection string postgres://secret@host", ErrorCategory.STORAGE_ERROR)

    response = client.get("/leak")
    assert response.status_code == 500
    assert "secret" not in response.text


def test_an_empty_or_too_long_message_is_told_what_to_do(client):
    """A person who sends nothing, or too much, is told how to fix it rather than 'not valid'."""
    from mani.models.api import SendMessageIn
    from mani.text import EMPTY_MESSAGE, TOO_LONG_MESSAGE

    app: FastAPI = client.app

    @app.post("/typed")
    def typed(body: SendMessageIn):
        return {"ok": True}

    for content, said in (("   ", EMPTY_MESSAGE), ("\u200b\u200b", EMPTY_MESSAGE), ("a" * 4001, TOO_LONG_MESSAGE)):
        response = client.post("/typed", json={"content": content})
        assert response.status_code == 422 and response.json()["error"]["message"] == said
    assert client.post("/typed", json={"content": "hello"}).status_code == 200


def test_an_error_report_carries_no_request_body_and_no_local_variables(monkeypatch):
    """Their message is the request body and transcripts sit in local variables; neither may reach Sentry."""
    import sentry_sdk

    from mani.config import get_settings

    seen = {}
    monkeypatch.setattr(get_settings(), "sentry_dsn", "https://key@o0.ingest.sentry.io/0")
    monkeypatch.setattr(sentry_sdk, "init", lambda **options: seen.update(options))

    create_app()

    assert seen["send_default_pii"] is False
    assert seen["include_local_variables"] is False
    assert seen["max_request_body_size"] == "never"


def test_a_request_the_database_refuses_gets_the_error_shape_and_never_its_values(client, caplog):
    """An unknown exercise id or a prompt name already taken reached the client as a plain-text 500. A refused write is
    the request's fault, and the database's detail can carry the values written, so only the constraint is logged."""
    import asyncpg

    app: FastAPI = client.app
    secret = "a value from the request"

    @app.post("/taken")
    def taken():
        raise asyncpg.UniqueViolationError(f'duplicate key value violates unique constraint "prompts_name_key" {secret}')

    @app.post("/missing")
    def missing():
        raise asyncpg.ForeignKeyViolationError(f'insert violates foreign key constraint {secret}')

    with caplog.at_level(logging.WARNING):
        conflict, unknown = client.post("/taken"), client.post("/missing")
    assert (conflict.status_code, conflict.json()["error"]["category"]) == (409, "conflict")
    assert (unknown.status_code, unknown.json()["error"]["category"]) == (422, "invalid_request")
    assert secret not in caplog.text and secret not in conflict.text + unknown.text
