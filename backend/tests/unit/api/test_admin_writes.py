# ABOUTME: What the admin write routes accept and refuse: a missing required field is the request's fault, and a field
# ABOUTME: sent as null is cleared. No database: the admin connection and the writes are faked.

import uuid

import pytest
from fastapi.testclient import TestClient

from main import create_app
from mani.auth.deps import require_admin
from mani.auth.jwt import Claims
from mani.db import config_tables
from mani.db import exercises as exercises_db
from mani.db.deps import admin_conn


class FakeConn:
    """Records the one statement an update runs and returns no row."""

    def __init__(self) -> None:
        self.sql, self.args = "", ()

    async def fetchrow(self, sql, *args):
        self.sql, self.args = sql, args


@pytest.fixture
def admin():
    app = create_app()
    conn = FakeConn()
    app.dependency_overrides[require_admin] = lambda: Claims.acting_as(uuid.uuid4())
    app.dependency_overrides[admin_conn] = lambda: conn
    return TestClient(app), conn


def test_an_exercise_missing_its_title_category_or_audio_is_refused_as_the_requests_fault(admin):
    """It answered 500, a server fault, for a request that only lacked a field."""
    client, _ = admin
    response = client.post("/v1/admin/exercises", json={"title": "Breathing"})
    assert (response.status_code, response.json()["error"]["category"]) == (422, "invalid_request")


async def test_a_field_sent_as_null_is_cleared_and_one_left_out_is_kept():
    """Null fields were dropped before the write, so an exercise could never go back to the ordinary library one."""
    conn = FakeConn()
    await exercises_db.update(conn, uuid.uuid4(), exercises_db.ExerciseInput(framework_id=None))
    assignments = conn.sql.split(" set ")[1].split(" where ")[0]
    assert assignments == "framework_id = $2" and conn.args[1:] == (None,)


def test_a_prompt_field_sent_as_null_is_cleared(admin, monkeypatch):
    client, _ = admin
    seen = {}

    async def update_prompt(conn, prompt_id, changes, **_):
        seen.update(changes)

    monkeypatch.setattr(config_tables, "update_prompt", update_prompt)
    client.patch(f"/v1/admin/prompts/{uuid.uuid4()}", json={"description": None})
    assert seen == {"description": None}
