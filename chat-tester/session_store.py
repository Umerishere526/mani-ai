# ABOUTME: Keeps a signed-in session across a browser reload, which st.session_state cannot.
# ABOUTME: The refresh token lives in a local file; only its key is in the browser, in a cookie and never in the URL.

from __future__ import annotations

import json
import os
import pathlib
import secrets
import stat
import tempfile
import time
from dataclasses import dataclass

import streamlit as st

import client as mani

# st.session_state is per-connection memory: a reload opens a new connection and it is gone,
# which is why reloading used to drop a signed-in person back to the login screen mid-chat.
# st.context.cookies is read-only in Streamlit 1.64, so the page's own script writes the cookie
# (sync_cookie) and the next connection reads it here.
#
# The key is a credential for as long as its file lives: whoever holds it is signed in as that
# account. A cookie stays in the browser that signed in; a URL is shared, bookmarked, logged and
# shown in screenshots, and a link can hand somebody a key that is not theirs.
COOKIE = "mani_tester_session"
TTL_SECONDS = 7 * 24 * 60 * 60


def cookie_name(url: str | None) -> str:
    """The cookie's name on the page at `url`. Over HTTPS it carries the __Host- prefix, which a browser accepts only
    from this host with Secure set: a cookie another site sets for the parent domain cannot stand in for it. Plain
    HTTP, which is a developer's own machine, cannot set a Secure cookie in every browser and keeps the bare name."""
    return f"__Host-{COOKIE}" if (url or "").startswith("https:") else COOKIE

# Alongside Streamlit's own temp files rather than in the repo, so a stray token is never
# committed and a machine reboot clears them.
#
# This is per-instance state, which is the one thing to know before deploying: a reload is
# only recognised by the instance that handled the sign-in. On a single container (which is
# how this tool is run) that is every reload. Behind more than one replica, a reload that
# lands elsewhere falls back to the login screen - no worse than today's behaviour, never an
# error - and a container restart signs everyone out the same way. Set
# CHAT_TESTER_SESSION_DIR to a mounted volume to survive restarts; sharing sessions across
# replicas would need a real store (Redis, a table), which this tool does not warrant.
STORE = pathlib.Path(
    os.environ.get("CHAT_TESTER_SESSION_DIR")
    or pathlib.Path(tempfile.gettempdir()) / "mani-chat-tester-sessions"
)


@dataclass(frozen=True)
class Stored:
    key: str
    user_id: str
    email: str
    refresh_token: str


def _path(key: str) -> pathlib.Path:
    # The key is generated here and never read from the browser without this check, so a
    # crafted ../../etc/passwd cannot escape the directory, and a key is safe inside the script.
    if not key.isalnum():
        raise ValueError("bad session key")
    return STORE / f"{key}.json"


def _private_store() -> None:
    """Make sure the directory is this user's alone before a token goes into it. The default is in the temp
    directory every local user shares, where somebody else can create it first and then read, swap or delete
    what is stored; one that is not ours is refused."""
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    found = STORE.lstat()
    if not stat.S_ISDIR(found.st_mode) or found.st_uid != os.getuid():
        raise PermissionError(f"{STORE} belongs to somebody else")
    os.chmod(STORE, 0o700)


def remember(session: mani.Session, email: str, key: str | None = None) -> str | None:
    """Store the session and return the key that reopens it, or None if it cannot be stored. With `key`, the
    session already stored under it is replaced, so every tab of one sign-in goes on holding the same key.

    None is a working state, not a failure: the person is signed in either way, they just
    lose it on a reload, which is exactly how this behaved before. A read-only filesystem
    must not stop somebody signing in.
    """
    key = key or secrets.token_urlsafe(24).replace("-", "").replace("_", "")
    payload = {
        "user_id": session.user_id,
        "email": email,
        "refresh_token": session.refresh_token,
        "at": time.time(),
    }
    try:
        _private_store()
        # Created readable by its owner only: a mode set after writing leaves a moment when others can read it.
        opened = os.open(_path(key), os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
        with os.fdopen(opened, "w") as file:
            file.write(json.dumps(payload))
    except OSError:
        return None
    return key


def recall(key: str) -> Stored | None:
    """What was stored under this key, if it is still there and still fresh. Nothing is read from a directory that
    is not this user's alone: a session found there could be one somebody else put in."""
    try:
        path = _path(key)
    except ValueError:
        return None
    try:
        _private_store()
        payload = json.loads(path.read_text())
    except (json.JSONDecodeError, OSError):
        return None
    if time.time() - payload.get("at", 0) > TTL_SECONDS:
        path.unlink(missing_ok=True)
        return None
    return Stored(key, payload["user_id"], payload["email"], payload["refresh_token"])


def forget(key: str | None) -> None:
    if not key:
        return
    try:
        _path(key).unlink(missing_ok=True)
    except ValueError:
        pass


def restore() -> bool:
    """Put a signed-in session back into st.session_state after a reload.

    True when somebody is now signed in. The refresh token is exchanged for a fresh access
    token, so an expired one signs them out properly rather than failing on the first call.
    """
    key = st.context.cookies.get(cookie_name(st.context.url))
    if not key:
        return False
    stored = recall(key)
    if stored is None:
        return False
    try:
        session = mani.refresh(
            mani.Session(stored.user_id, access_token="", refresh_token=stored.refresh_token)
        )
    except (RuntimeError, mani.ApiError):
        forget(key)
        return False

    # Supabase rotates the refresh token on every exchange, so the stored one is now spent.
    st.session_state.session_key = remember(session, stored.email, key)
    if st.session_state.session_key is None:
        forget(key)
    st.session_state.client = mani.ManiClient(session=session)
    st.session_state.user_id = session.user_id
    st.session_state.email = stored.email
    return True


def start(session: mani.Session, email: str) -> None:
    """Remember a session just signed in; sync_cookie hands its key to the browser."""
    st.session_state.session_key = remember(session, email)


def end() -> None:
    """Sign out: the stored session goes, and with it what the browser's key could open."""
    forget(st.session_state.get("session_key"))


def cookie_script(key: str | None) -> str:
    """The script that makes the browser's cookie match: this key for as long as its file lives, or no cookie.
    Sent only by this page to this page (SameSite=Strict), and only over HTTPS wherever the page is served on it."""
    if key is not None and not key.isalnum():
        raise ValueError("bad session key")
    value, age = (key, TTL_SECONDS) if key else ("", 0)
    return (
        '<script>document.cookie = (location.protocol === "https:" ? "__Host-" : "") + '
        f'"{COOKIE}={value}; path=/; max-age={age}; samesite=strict"'
        ' + (location.protocol === "https:" ? "; secure" : "");</script>'
    )


def sync_cookie() -> None:
    """Called on every run of the page: a signed-in page gives the browser its key, and a page nobody is signed in
    on takes away a key the browser sent that opens nothing. On every run because sign-in ends in a rerun, and a
    script sent just before one never runs."""
    key = st.session_state.get("session_key")
    if key is None and not st.context.cookies.get(cookie_name(st.context.url)):
        return
    st.html(cookie_script(key), unsafe_allow_javascript=True)
