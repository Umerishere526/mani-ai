# ABOUTME: Checks that a thread's history is paged in from its newest message back to its first.
# ABOUTME: Serves pages from a fake backend that is as paged as the real one; needs no services.

from __future__ import annotations

import client as mani


class PagedBackend(mani.ManiClient):
    """Serves a thread's messages newest first, `limit` at a time, with a cursor to the next page."""

    def __init__(self, total: int) -> None:
        super().__init__(session=mani.Session("user", "token", "refresh"))
        self.stored = [{"content": f"m{i}"} for i in range(total)]
        self.cursors_seen: list[str | None] = []

    def _call(self, method, path, **kwargs):
        params = kwargs["params"]
        self.cursors_seen.append(params.get("cursor"))
        end = int(params["cursor"]) if params.get("cursor") else len(self.stored)
        start = max(0, end - params["limit"])
        return {
            "messages": self.stored[start:end][::-1],
            "next_cursor": str(start) if start > 0 else None,
        }


def test_full_history_follows_the_cursor_to_the_first_message():
    backend = PagedBackend(total=250)

    history = backend.full_history("thread")

    assert [m["content"] for m in history] == [f"m{i}" for i in range(250)]
    assert backend.cursors_seen == [None, "150", "50"]


def test_every_request_carries_the_browsers_time_zone_when_known(monkeypatch):
    """The backend gives Mani today's date where the person is, from this header."""
    sent = {}

    def request(method, url, headers, **kwargs):
        sent.update(headers)
        return type("Response", (), {"status_code": 200, "ok": True, "content": b"{}", "json": dict})()

    monkeypatch.setattr(mani.requests, "request", request)
    backend = mani.ManiClient(session=mani.Session("user", "token", "refresh"), time_zone="America/Chicago")
    backend.get_profile()
    assert sent["X-Time-Zone"] == "America/Chicago"
    sent.clear()
    mani.ManiClient(session=mani.Session("user", "token", "refresh")).get_profile()
    assert "X-Time-Zone" not in sent


def test_a_voice_upload_is_multipart_and_retried_once_with_a_fresh_token(monkeypatch):
    """The upload had its own copy of the refresh and error handling; it now goes through the same call as the rest."""
    sent = []

    def request(method, url, headers, **kwargs):
        sent.append((headers.get("Authorization"), headers.get("Content-Type"), "files" in kwargs, kwargs["timeout"]))
        status = 401 if len(sent) == 1 else 200
        return type("Response", (), {"status_code": status, "ok": status == 200, "content": b"1",
                                     "json": lambda self: {"text": "hello"}})()

    monkeypatch.setattr(mani.requests, "request", request)
    monkeypatch.setattr(mani, "refresh", lambda session: mani.Session("user", "fresh", "refresh"))
    backend = mani.ManiClient(session=mani.Session("user", "stale", "refresh"))
    assert backend.transcribe_audio(b"wav") == "hello"
    assert sent == [("Bearer stale", None, True, 60), ("Bearer fresh", None, True, 60)]
