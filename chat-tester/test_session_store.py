# ABOUTME: Tests for what the tester hands the browser to stay signed in across a reload: a cookie
# ABOUTME: holding the stored session's key, taken away again at sign-out, and never anything else.

import pytest

import session_store


def test_a_signed_in_page_gives_the_browser_its_key_as_a_cookie_for_as_long_as_the_session_is_kept():
    script = session_store.cookie_script("abc123")
    assert f"{session_store.COOKIE}=abc123; path=/; max-age={session_store.TTL_SECONDS}; samesite=strict" in script


def test_a_signed_out_page_takes_the_cookie_away():
    assert f"{session_store.COOKIE}=; path=/; max-age=0;" in session_store.cookie_script(None)


def test_a_key_that_could_end_the_cookie_or_the_script_is_refused():
    with pytest.raises(ValueError):
        session_store.cookie_script('x"; alert(1); "')


def test_a_stored_session_is_found_by_its_key_and_gone_once_forgotten(tmp_path, monkeypatch):
    monkeypatch.setattr(session_store, "STORE", tmp_path)
    session = session_store.mani.Session("user-1", access_token="a", refresh_token="r")
    key = session_store.remember(session, "t@example.test")
    assert session_store.recall(key) == session_store.Stored(key, "user-1", "t@example.test", "r")
    # A reload keeps the key and stores the token Supabase gave in exchange for the spent one.
    renewed = session_store.mani.Session("user-1", access_token="a2", refresh_token="r2")
    assert session_store.remember(renewed, "t@example.test", key) == key
    assert session_store.recall(key).refresh_token == "r2"
    session_store.forget(key)
    assert session_store.recall(key) is None


def test_a_stored_session_is_readable_by_its_owner_only(tmp_path, monkeypatch):
    store = tmp_path / "sessions"
    store.mkdir(mode=0o755)
    monkeypatch.setattr(session_store, "STORE", store)

    key = session_store.remember(session_store.mani.Session("u1", access_token="a", refresh_token="r"), "a@test.dev")

    assert (store.stat().st_mode & 0o777, (store / f"{key}.json").stat().st_mode & 0o777) == (0o700, 0o600)


def test_nothing_is_stored_in_a_directory_somebody_else_made(tmp_path, monkeypatch):
    monkeypatch.setattr(session_store, "STORE", tmp_path)
    monkeypatch.setattr(session_store.os, "getuid", lambda: tmp_path.stat().st_uid + 1)

    assert session_store.remember(session_store.mani.Session("u1", access_token="a", refresh_token="r"), "a@test.dev") is None
    assert list(tmp_path.iterdir()) == []


def test_over_https_the_cookie_is_one_only_this_host_can_set():
    """The audit of 2026-12-18: a site beside the tester under the same parent domain could set the cookie for that
    domain and sign a visitor in to its own account. A browser takes a __Host- cookie from the host itself only."""
    assert session_store.cookie_name("https://tester.example.test/") == f"__Host-{session_store.COOKIE}"
    assert session_store.cookie_name("http://localhost:8501/") == session_store.COOKIE
    script = session_store.cookie_script("abc123")
    assert f'(location.protocol === "https:" ? "__Host-" : "") + "{session_store.COOKIE}=abc123' in script


def test_nothing_is_read_from_a_directory_somebody_else_made(tmp_path, monkeypatch):
    """The audit of 2026-12-18: only storing checked whose the directory is, so a session somebody else put there
    was read back and signed the visitor in as them."""
    monkeypatch.setattr(session_store, "STORE", tmp_path)
    key = session_store.remember(session_store.mani.Session("u1", access_token="a", refresh_token="r"), "a@test.dev")
    assert session_store.recall(key) is not None
    monkeypatch.setattr(session_store.os, "getuid", lambda: tmp_path.stat().st_uid + 1)

    assert session_store.recall(key) is None
