# ABOUTME: A thin HTTP client for the real Mani API, signed in through local Supabase Auth.
# ABOUTME: Everything a conversation does goes through the same endpoints a real app calls.

from __future__ import annotations

import base64
import json
import logging
import os
import threading
import uuid
from dataclasses import dataclass
from typing import Any

import asyncpg
import requests
import urllib3
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

API_BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000")
DATABASE_URL = os.environ.get("DATABASE_URL", "")
SUPABASE_URL = os.environ.get("SUPABASE_URL", "http://127.0.0.1:54341")
SUPABASE_ANON_KEY = os.environ.get("SUPABASE_ANON_KEY", "")
SUPABASE_SERVICE_ROLE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")


# The claim the backend reads to make an account an admin (backend/mani/auth/jwt.py). It lives in
# app_metadata, which only the service role can write - signing up cannot set it.
ADMIN_ROLE = "admin"

# Above the backend's own deadline for a chat reply (chat_deadline_seconds, 45), so a slow turn comes back
# as the backend's "took too long" error rather than this tool giving up first.
REQUEST_TIMEOUT_SECONDS = 90


class ApiError(Exception):
    """What the backend actually said, in its own error shape."""

    def __init__(self, status: int, body: dict[str, Any]) -> None:
        self.status = status
        self.body = body
        error = body.get("error", {})
        if error:
            super().__init__(f"{status} {error.get('category', 'unknown')}: {error.get('message')}")
        else:
            # Not the backend's own error shape - a platform-level response (a host's
            # generic 404/500 page, a proxy timeout) that never reached our app at all.
            super().__init__(f"{status}: {body.get('raw', 'no body')}")


@dataclass
class Session:
    user_id: str
    access_token: str
    refresh_token: str


def _auth(path: str, body: dict[str, Any], key: str) -> requests.Response:
    try:
        return requests.post(
            f"{SUPABASE_URL}/auth/v1/{path}", json=body,
            headers={"apikey": key, "Authorization": f"Bearer {key}"}, timeout=10,
        )
    except requests.ConnectionError as exc:
        raise RuntimeError(
            f"Supabase Auth is not reachable at {SUPABASE_URL} - is `supabase start` running?"
        ) from exc


def _session(body: dict[str, Any]) -> Session:
    return Session(body["user"]["id"], body["access_token"], body["refresh_token"])


def _reason(response: requests.Response) -> str:
    """Supabase Auth's own words for a refusal, whichever field this endpoint puts them in."""
    try:
        body = response.json()
    except ValueError:
        return response.text
    return body.get("msg") or body.get("error_description") or body.get("message") or response.text


def _require_keys() -> None:
    if not (SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY):
        raise RuntimeError(
            "SUPABASE_ANON_KEY and SUPABASE_SERVICE_ROLE_KEY are not set - "
            "`supabase status -o env` prints both; see .env.example"
        )


def sign_in_with_password(email: str, password: str) -> Session:
    """A real Supabase sign-in, so the backend verifies these tokens exactly as a phone's."""
    _require_keys()
    response = _auth(
        "token?grant_type=password", {"email": email.strip(), "password": password},
        SUPABASE_ANON_KEY,
    )
    if not response.ok:
        raise RuntimeError(f"Could not sign in: {_reason(response)}")
    return _session(response.json())


def sign_up(email: str, password: str) -> Session:
    """A new test account, created confirmed, then signed straight in.

    Created through the Admin API rather than the public signup endpoint. Signup sends a
    real confirmation email even when nothing ever reads it, and the project's default mail
    service allows only two an hour - a limit meant for a handful of early logins, not a demo
    tool creating test accounts. Admin-created users need no confirming and send no mail, so
    the same two calls every deploy target uses (Admin API, then a password sign-in) never
    touch that limit.
    """
    _require_keys()
    email = email.strip()
    created = requests.post(
        f"{SUPABASE_URL}/auth/v1/admin/users",
        json={"email": email, "password": password, "email_confirm": True},
        headers={"apikey": SUPABASE_SERVICE_ROLE_KEY,
                 "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}"},
        timeout=10,
    )
    if not created.ok:
        raise RuntimeError(f"Could not sign up: {_reason(created)}")
    return sign_in_with_password(email, password)


def _admin_headers() -> dict[str, str]:
    return {"apikey": SUPABASE_SERVICE_ROLE_KEY,
            "Authorization": f"Bearer {SUPABASE_SERVICE_ROLE_KEY}"}


def _account_for(email: str) -> dict[str, Any]:
    """The auth user for this email. GoTrue's admin API has no email filter, so scan pages."""
    wanted = email.strip().lower()
    page = 1
    while True:
        listed = requests.get(
            f"{SUPABASE_URL}/auth/v1/admin/users",
            params={"page": page, "per_page": 1000}, headers=_admin_headers(), timeout=10,
        )
        if not listed.ok:
            raise RuntimeError(f"Could not look up the account: {_reason(listed)}")
        users = listed.json().get("users", [])
        for user in users:
            if (user.get("email") or "").lower() == wanted:
                return user
        if len(users) < 1000:
            raise RuntimeError("No account with that email.")
        page += 1


def reset_password(email: str, new_password: str) -> Session:
    """Set a new password for this email straight from the page, then sign in.

    No email and no code, so the tester needs no mail setup. That also means anyone who can
    reach the page can reset any ordinary account's password: keep the page non-public. An
    admin account is refused - whoever reset it could read every person's conversations.
    """
    _require_keys()
    account = _account_for(email)
    if (account.get("app_metadata") or {}).get("admin_role") == ADMIN_ROLE:
        raise RuntimeError(
            "This account's password cannot be reset here. Ask whoever runs the project to reset it."
        )
    updated = requests.put(
        f"{SUPABASE_URL}/auth/v1/admin/users/{account['id']}",
        json={"password": new_password}, headers=_admin_headers(), timeout=10,
    )
    if not updated.ok:
        raise RuntimeError(f"Could not set the new password: {_reason(updated)}")
    return sign_in_with_password(email, new_password)


def is_admin(session: Session) -> bool:
    """Whether this session's token carries the admin claim, to choose which screen to show.

    Read without verifying the signature: it only decides what this page draws. The backend
    verifies the token and refuses admin reads to anyone else, and refuses chat to an admin.
    """
    payload = session.access_token.split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    return (claims.get("app_metadata") or {}).get("admin_role") == ADMIN_ROLE


def refresh(session: Session) -> Session:
    """A new access token for the same session, as a real app gets one when it expires."""
    response = _auth(
        "token?grant_type=refresh_token", {"refresh_token": session.refresh_token},
        SUPABASE_ANON_KEY,
    )
    if not response.ok:
        # An ApiError, as every other failed call is, so the page shows it instead of crashing.
        raise ApiError(401, {"error": {"category": "unauthenticated",
                                       "message": "Your session has ended. Sign out and sign in again."}})
    return _session(response.json())


def _never_connected(exc: requests.exceptions.ConnectionError) -> bool:
    """Whether the connection was never made (refused, no such host, a connect timeout), so the request never left."""
    reason = getattr(exc.args[0] if exc.args else None, "reason", None)
    return isinstance(reason, (urllib3.exceptions.NewConnectionError, urllib3.exceptions.ConnectTimeoutError))


@dataclass
class ManiClient:
    """Every call here is exactly what a real client's chat screen would make."""

    session: Session
    base_url: str = API_BASE_URL
    # The browser's time zone (st.context.timezone), sent so the backend can give Mani today's date where they are.
    time_zone: str | None = None

    def _request(self, method: str, path: str, *, timeout: float = REQUEST_TIMEOUT_SECONDS,
                 **kwargs) -> requests.Response:
        headers = {
            "Authorization": f"Bearer {self.session.access_token}",
            # A file upload sets its own multipart type; everything else is JSON.
            **({} if "files" in kwargs else {"Content-Type": "application/json"}),
            **({"X-Time-Zone": self.time_zone} if self.time_zone else {}),
        }
        return requests.request(method, f"{self.base_url}{path}", headers=headers, timeout=timeout, **kwargs)

    def _attempt(self, method: str, path: str, **kwargs) -> requests.Response:
        """One request. A backend nobody could connect to answers as an ApiError, as every refusal does, since nothing
        was sent or stored. A connection dropped after the request went out is left as it is: the backend may still
        finish that request, as it may after a timeout."""
        try:
            return self._request(method, path, **kwargs)
        except requests.exceptions.ConnectionError as exc:
            if not _never_connected(exc):
                raise
            raise ApiError(503, {"error": {"category": "unreachable",
                                           "message": f"The backend at {self.base_url} is not reachable."}}) from exc

    def _call(self, method: str, path: str, **kwargs) -> dict[str, Any]:
        response = self._attempt(method, path, **kwargs)
        if response.status_code == 401:
            # Supabase access tokens last an hour; a demo runs longer than that.
            self.session = refresh(self.session)
            response = self._attempt(method, path, **kwargs)
        if not response.ok:
            try:
                body = response.json()
            except requests.exceptions.JSONDecodeError:
                # A platform-level page (host 404, proxy timeout) never shaped like ours.
                body = {"raw": response.text[:300]}
            raise ApiError(response.status_code, body)
        return response.json() if response.content else {}

    def opening(self) -> dict[str, Any]:
        """GET /v1/threads/opening - what a new conversation shows before the person has written anything: Mani's
        greeting, the style buttons and what Mani says once each is tapped. Nothing is stored by asking."""
        return self._call("GET", "/v1/threads/opening")

    def current_thread(self) -> dict[str, Any]:
        """GET /v1/threads/current - what a real app calls on opening the app: the conversation they last wrote in,
        or no thread when the app shows a new conversation's opening.

        The backend answers with only the thread's newest few messages; the rest is paged in
        so a reload shows the whole conversation.
        """
        current = self._call("GET", "/v1/threads/current")
        if current["thread"]:
            current["messages"] = self.full_history(current["thread"]["id"])
        return current

    def start_thread(self, content: str, style: str | None, client_message_id: str | None = None) -> dict[str, Any]:
        """POST /v1/threads - the person's first message creates the conversation: the backend writes Mani's greeting,
        the style they tapped (if any) with its opener, then runs the message as a turn. Returns the thread and the turn."""
        started = self._call(
            "POST", "/v1/threads",
            json={"content": content, "client_message_id": client_message_id or str(uuid.uuid4()), "style": style},
        )
        self._ask_for_follow_up(started["thread"]["id"], started["turn"])
        return started

    def send_message(self, thread_id: str, content: str, client_message_id: str | None = None) -> dict[str, Any]:
        turn = self._call(
            "POST", f"/v1/threads/{thread_id}/messages",
            json={"content": content, "client_message_id": client_message_id or str(uuid.uuid4())},
        )
        self._ask_for_follow_up(thread_id, turn)
        return turn

    def edit_message(self, thread_id: str, message_id: str, content: str) -> dict[str, Any]:
        """POST /v1/threads/{id}/messages/{message_id}/edit - replaces the last message and Mani's reply to it."""
        turn = self._call("POST", f"/v1/threads/{thread_id}/messages/{message_id}/edit", json={"content": content})
        self._ask_for_follow_up(thread_id, turn)
        return turn

    def follow_up(self, thread_id: str, message_id: str) -> dict[str, Any]:
        """POST /v1/threads/{id}/messages/{message_id}/follow-up - what the turn left for after its reply: Mani's
        reading of them, and the summary when it is due. The backend can no longer run these after its response
        (Vercel stops the instance once a response is sent), so the app asks once the reply is in hand."""
        return self._call("POST", f"/v1/threads/{thread_id}/messages/{message_id}/follow-up")

    def _ask_for_follow_up(self, thread_id: str, turn: dict[str, Any]) -> None:
        if turn.get("follow_up_pending") and turn.get("id"):
            self._in_background(lambda: self.follow_up(thread_id, turn["id"]), "follow-up")

    @staticmethod
    def _in_background(work, what: str) -> None:
        # On a thread of its own, so the reply shows at once and nobody waits for it. Its failure costs Mani some
        # of what it knows of them, never the conversation, so it is logged and dropped.
        def run() -> None:
            try:
                work()
            except Exception:
                logger.exception("%s failed", what)

        threading.Thread(target=run, name=f"mani-{what}", daemon=True).start()

    def last_user_message_id(self, thread_id: str) -> str:
        return next(m["id"] for m in reversed(self.full_history(thread_id)) if m["role"] == "user")

    def full_history(self, thread_id: str) -> list[dict[str, Any]]:
        """Every message of a thread, oldest first.

        GET /v1/threads/{id}/messages returns one page, newest first, with a cursor to the
        next older page; this follows the cursor to the beginning of the conversation.
        """
        newest_first: list[dict[str, Any]] = []
        cursor = None
        while True:
            params = {"limit": 100, **({"cursor": cursor} if cursor else {})}
            page = self._call("GET", f"/v1/threads/{thread_id}/messages", params=params)
            # Each of Mani's replies carries the person's own rating of it, if they gave one.
            rated = page.get("feedback") or {}
            newest_first.extend({**m, "feedback": rated.get(m.get("id"))} for m in page["messages"])
            cursor = page.get("next_cursor")
            if not cursor:
                return newest_first[::-1]

    def list_threads(self, limit: int = 20) -> list[dict[str, Any]]:
        """GET /v1/threads - the person's conversations, most recently active first."""
        return self._call("GET", "/v1/threads", params={"limit": limit})["threads"]

    def open_thread(self, thread_id: str) -> dict[str, Any]:
        """A conversation to continue: the thread and all its messages, oldest first.

        Buttons come back live only on Mani's newest message, as in the apps.
        """
        thread = self._call("GET", f"/v1/threads/{thread_id}")
        return {"thread": thread, "messages": self.full_history(thread_id)}

    def admin_threads(self, search: str = "", limit: int = 200) -> dict[str, Any]:
        """GET /v1/admin/threads - every person's conversations, newest activity first. Admin only."""
        params = {"limit": limit, **({"search": search.strip()} if search.strip() else {})}
        return self._call("GET", "/v1/admin/threads", params=params)

    def admin_transcript(self, thread_id: str) -> dict[str, Any]:
        """GET /v1/admin/threads/{id} - one conversation in full, oldest first. Admin only.

        The backend logs each call as a read of that conversation.
        """
        return self._call("GET", f"/v1/admin/threads/{thread_id}")

    def list_exercises(self) -> list[dict[str, Any]]:
        """GET /v1/exercises - the whole library, each item with a signed audio link and the person's own rating."""
        return self._call("GET", "/v1/exercises")

    def rate_exercise(self, exercise_id: str, rating: str, reason: str | None = None) -> dict[str, Any]:
        """PUT /v1/exercises/{id}/feedback - a 👍 ("up") or 👎 ("down") on an exercise, replacing any earlier one."""
        return self._call("PUT", f"/v1/exercises/{exercise_id}/feedback", json={"rating": rating, "reason": reason})

    def clear_exercise_rating(self, exercise_id: str) -> None:
        """DELETE /v1/exercises/{id}/feedback - the exercise goes back to unrated."""
        self._call("DELETE", f"/v1/exercises/{exercise_id}/feedback")

    def rate_reply(self, thread_id: str, message_id: str, rating: str, reason: str | None = None) -> dict[str, Any]:
        """PUT /v1/threads/{id}/messages/{message_id}/feedback - a 👍 or 👎 on one of Mani's replies, with a note."""
        return self._call("PUT", f"/v1/threads/{thread_id}/messages/{message_id}/feedback",
                          json={"rating": rating, "reason": reason})

    def clear_reply_rating(self, thread_id: str, message_id: str) -> None:
        """DELETE /v1/threads/{id}/messages/{message_id}/feedback - the reply goes back to unrated."""
        self._call("DELETE", f"/v1/threads/{thread_id}/messages/{message_id}/feedback")

    def admin_exercise_feedback(self, search: str = "") -> list[dict[str, Any]]:
        """GET /v1/admin/exercise-feedback - every person's library ratings, newest first. Admin only."""
        params = {"search": search.strip()} if search.strip() else {}
        return self._call("GET", "/v1/admin/exercise-feedback", params=params)

    def crisis_resources(self) -> list[dict[str, Any]]:
        """GET /v1/crisis/resources - the help numbers shown while the person's chat is paused."""
        return self._call("GET", "/v1/crisis/resources")

    def get_profile(self) -> dict[str, Any]:
        """GET /v1/profile - what onboarding collected, the nickname among it."""
        return self._call("GET", "/v1/profile")

    def set_profile(self, nickname: str) -> dict[str, Any]:
        """PUT /v1/profile - what onboarding calls, so the greeting can use their name."""
        return self._call("PUT", "/v1/profile", json={"nickname": nickname})

    def transcribe_audio(self, audio_bytes: bytes, filename: str = "recording.wav") -> str:
        """POST /v1/audio/transcriptions - voice in, text out, as a multipart upload."""
        return self._call("POST", "/v1/audio/transcriptions", files={"file": (filename, audio_bytes, "audio/wav")},
                          timeout=60)["text"]


async def framework_debug_state(thread_id: str) -> dict[str, Any] | None:
    """Direct read of thread_technique_state - not something a real client ever does.

    This is the one deliberate exception to "talk to the API like a real client": the
    whole point of this tool is watching when and which framework activates, and that
    state is not exposed on any response today. A dev-only inspector, read-only, clearly
    separate from the client calls above.
    """
    if not DATABASE_URL:
        return None
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        row = await conn.fetchrow(
            "select framework_id, outcome, phase, at_message_count, physical_response, conversation_effect "
            "from public.thread_technique_state where thread_id = $1",
            uuid.UUID(thread_id),
        )
        return dict(row) if row else None
    finally:
        await conn.close()


async def recent_call_costs(thread_id: str, limit: int = 5) -> list[dict[str, Any]]:
    """The last few admin.llm_calls rows for this thread - same caveat as above."""
    if not DATABASE_URL:
        return []
    conn = await asyncpg.connect(DATABASE_URL)
    try:
        rows = await conn.fetch(
            "select purpose, outcome, model, input_tokens, output_tokens, "
            "cached_input_tokens, latency_ms, created_at "
            "from admin.llm_calls where thread_id = $1 order by created_at desc limit $2",
            uuid.UUID(thread_id), limit,
        )
        return [dict(r) for r in rows]
    finally:
        await conn.close()


