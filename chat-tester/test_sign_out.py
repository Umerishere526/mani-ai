# ABOUTME: Tests that signing out ends the session at Supabase and not only on this page: a token past its time
# ABOUTME: is renewed so the refusal of an expired one never leaves the session alive, and an outage stops nothing.

import requests

import client as mani


class FakeAuth:
    """Supabase Auth's two endpoints sign-out uses, keeping the token each logout was asked with."""

    def __init__(self, live_token: str, reachable: bool = True) -> None:
        self.live_token, self.reachable, self.logged_out = live_token, reachable, []

    def post(self, url: str, **request) -> requests.Response:
        if not self.reachable:
            raise requests.ConnectionError("down")
        response = requests.Response()
        if url.endswith("/logout"):
            token = request["headers"]["Authorization"].removeprefix("Bearer ")
            self.logged_out.append(token)
            response.status_code = 204 if token == self.live_token else 401
        else:
            response.status_code = 200
            response._content = b'{"user": {"id": "u1"}, "access_token": "renewed", "refresh_token": "r2"}'
        return response


def test_sign_out_ends_the_session_at_supabase(monkeypatch):
    auth = FakeAuth(live_token="a1")
    monkeypatch.setattr(mani.requests, "post", auth.post)
    mani.sign_out(mani.Session("u1", access_token="a1", refresh_token="r1"))
    assert auth.logged_out == ["a1"]


def test_an_expired_token_is_renewed_so_the_session_still_ends(monkeypatch):
    auth = FakeAuth(live_token="renewed")
    monkeypatch.setattr(mani.requests, "post", auth.post)
    mani.sign_out(mani.Session("u1", access_token="expired", refresh_token="r1"))
    assert auth.logged_out == ["expired", "renewed"]


def test_supabase_being_down_never_stops_a_sign_out(monkeypatch):
    monkeypatch.setattr(mani.requests, "post", FakeAuth(live_token="a1", reachable=False).post)
    mani.sign_out(mani.Session("u1", access_token="a1", refresh_token="r1"))
