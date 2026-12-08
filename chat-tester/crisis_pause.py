# ABOUTME: The safety pop-up: reads a pause from a turn, a profile or a refusal, and shows where to get help, the
# ABOUTME: number that fits leading, with the client's headings for a paused chat and for help shown while it stays open.

from __future__ import annotations

import html
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import streamlit as st

import client as mani

# The client's headings and buttons (her V2 safety protocol, Part Two 11): the heading says truthfully whether
# chatting is restricted. The numbers come from GET /v1/crisis/resources.
RESTRICTED = "Chat is temporarily unavailable."
SUPPORT_AVAILABLE = "Support is available right now."
GET_HELP = "Get help now"
GO_TO_LIBRARY = "Go to Library"
# Said after the help, as secondary text; how long is the pause's own length.
PAUSED_FOR = "For your safety, chat is paused for {length}."
LIBRARY = "You can still access our Library resources."
SUPPORT = (
    "If you are thinking about suicide or you need immediate support call or text {number} to connect with a trained "
    "crisis counselor"
)
EMERGENCY = "If you are in immediate danger, call {number}."
# Above the conversation after closing the pop-up.
WHILE_READING = "Chat is paused. You can read your conversation, and anything you write is still read for your safety."

# The pop-up in the middle of the window (auto margins keep a tall one scrollable from its top), its words centred.
STYLE = """<style>
[data-testid="stDialog"] > div { margin-block: auto; }
.pause-body { text-align: center; }
.pause-body p { margin: 0 0 1.1rem; }
.pause-body p.pause-secondary { font-size: .9rem; opacity: .75; }
.pause-body a { color: inherit !important; text-decoration: underline !important; }
</style>"""


@dataclass(frozen=True)
class Pause:
    """When the pause on their chat began and when it ends, and the number its pop-up leads with ("911" or "988")
    when the response that carried it said."""

    began: datetime
    ends: datetime
    lead: str | None = None


@dataclass(frozen=True)
class Help:
    """What the pop-up names, each None when the resources hold none: a line to call or text, and emergency
    services."""

    call: dict[str, Any] | None
    emergency: dict[str, Any] | None


# The backend's US reference lines, named when its resources cannot be read: a pop-up with no number to call is worse
# than one that may be stale (muhammad, 2026-11-24).
FALLBACK = Help(call={"phone": "988"}, emergency={"phone": "911"})


def _stamp(source: dict[str, Any], end: str) -> datetime | None:
    """`paused_<end>` of a turn or of a refusal's error details, or `chat_paused_<end>` of a profile or opening."""
    details = source.get("error", {}).get("details", {})
    stamps = (source.get(f"paused_{end}"), source.get(f"chat_paused_{end}"), details.get(f"paused_{end}"))
    stamp = next((s for s in stamps if s is not None), None)
    return None if stamp is None else datetime.fromisoformat(stamp)


def pause_in(source: dict[str, Any]) -> Pause | None:
    """The pause a turn, a profile or opening, or a refusal's error body carries; None when it carries none."""
    began, ends = _stamp(source, "from"), _stamp(source, "until")
    details = source.get("error", {}).get("details", {})
    lead = source.get("safety_lead") or source.get("chat_paused_lead") or details.get("safety_lead")
    return None if began is None or ends is None else Pause(began, ends, lead=lead)


def length(pause: Pause) -> str:
    """How long the pause runs, in the largest whole unit that holds it: "30 seconds", "15 minutes", "24 hours"."""
    seconds = max(1, round((pause.ends - pause.began).total_seconds()))
    unit_seconds, unit = next(((n, name) for n, name in ((3600, "hour"), (60, "minute")) if seconds % n == 0), (1, "second"))
    count = seconds // unit_seconds
    return f"{count} {unit}" if count == 1 else f"{count} {unit}s"


def pick(resources: list[dict[str, Any]]) -> Help:
    """The first resource of each kind the pop-up shows that has the number or link it needs."""

    def first(kind: str, field: str) -> dict[str, Any] | None:
        return next((r for r in resources if r.get("kind") == kind and r.get(field) is not None), None)

    return Help(call=first("support", "phone"), emergency=first("emergency", "phone"))


def help_line(found: Help, lead: str | None) -> dict[str, Any] | None:
    """The resource Get help now calls: emergency services when the pop-up leads with 911, the support line otherwise;
    whichever exists when the other is missing."""
    first, second = (found.emergency, found.call) if lead == "911" else (found.call, found.emergency)
    return first or second


def note(source: dict[str, Any]) -> bool:
    """Keeps the pause a response carries, so the next run shows the pop-up, and the help a reply shows while the chat
    stays open; says whether it carried a pause."""
    pause = pause_in(source)
    if pause is not None:
        st.session_state.pause = pause
    elif source.get("safety_screen") == "support":
        st.session_state.support = source.get("safety_lead") or "988"
    return pause is not None


def active(client: mani.ManiClient) -> Pause | None:
    """The pause that is running, or None. Asked of the backend on sign-in, on reload and once the stored pause has
    run out; every other run reads the stored one."""
    now = datetime.now(timezone.utc)
    stored = st.session_state.get("pause", "unread")
    if stored == "unread" or (stored is not None and stored.ends <= now):
        st.session_state.pause = pause_in(client.get_profile())
    pause = st.session_state.pause
    return pause if pause is not None and pause.ends > now else None


def support_due() -> str | None:
    """The number the support pop-up leads with while one is waiting to be shown; None otherwise."""
    return st.session_state.get("support")


def _number(resource: dict[str, Any]) -> str:
    """A resource's phone number as a link that calls it."""
    phone = html.escape(resource["phone"])
    return f'<a href="tel:{phone}">{phone}</a>'


def _help_lines(found: Help, lead: str | None) -> list[str]:
    """Where to get help, the line for `lead` first; a line whose number is missing is left out."""
    e = html.escape
    support = e(SUPPORT).format(number=_number(found.call)) if found.call is not None else None
    emergency = e(EMERGENCY).format(number=_number(found.emergency)) if found.emergency is not None else None
    ordered = (emergency, support) if lead == "911" else (support, emergency)
    return [line for line in ordered if line is not None]


def words(pause: Pause | None, found: Help, lead: str | None = None) -> str:
    """The pop-up's words as HTML: where to get help first, the number that fits leading; for a pause, the Library
    line and how long the pause runs after it, as secondary text."""
    e = html.escape
    lead = lead or (pause.lead if pause is not None else None)
    lines = [f"<p>{line}</p>" for line in _help_lines(found, lead)]
    if pause is not None:
        lines.append(f"<p>{e(LIBRARY)}</p>")
        lines.append(f'<p class="pause-secondary">{e(PAUSED_FOR.format(length=length(pause)))}</p>')
    return f'<div class="pause-body">{"".join(lines)}</div>'


@st.fragment(run_every=1)
def _reopen_when_over(pause: Pause) -> None:
    """Shows nothing; once the pause is over the whole page runs again, which opens the chat."""
    if datetime.now(timezone.utc) >= pause.ends:
        st.rerun()


def _show_library() -> None:
    st.session_state.view = "library"


def dismissal(pause: Pause) -> tuple[datetime, str | None]:
    """What closing a pause's pop-up records: the pause and the number it led with, so the pop-up opens again when a
    later reply leads with another number (a new emergency told during the pause)."""
    return pause.ends, pause.lead


def _dismiss() -> None:
    st.session_state.pause_dismissed = dismissal(st.session_state.pause)


def _dismiss_support() -> None:
    st.session_state.support = None


def dismissed(pause: Pause) -> bool:
    """Whether the person closed this pause's pop-up with its cross; a later pause, or the same one leading with
    another number, shows it again."""
    return st.session_state.get("pause_dismissed") == dismissal(pause)


def _found(client: mani.ManiClient) -> Help:
    """The help the backend lists, or its US reference lines when the list cannot be read."""
    try:
        return pick(client.crisis_resources())
    except mani.ApiError:
        return FALLBACK


def banner(client: mani.ManiClient, pause: Pause) -> None:
    """What the page shows beside the readable conversation once the pop-up is closed: that the chat is paused, and
    where to get help."""
    st.info(WHILE_READING)
    st.markdown(f'<div class="pause-body">{"".join(f"<p>{line}</p>" for line in _help_lines(_found(client), pause.lead))}</div>',
                unsafe_allow_html=True)
    _reopen_when_over(pause)


def _body(client: mani.ManiClient, pause: Pause | None, lead: str | None) -> None:
    st.html(STYLE)
    found = _found(client)
    st.markdown(words(pause, found, lead), unsafe_allow_html=True)
    line = help_line(found, lead or (pause.lead if pause is not None else None))
    get_help, library = st.columns(2)
    if line is not None:
        get_help.link_button(GET_HELP, f"tel:{line['phone']}", type="primary", use_container_width=True)
    if library.button(GO_TO_LIBRARY, use_container_width=True):
        st.session_state.support = None
        _show_library()
        st.rerun()
    if pause is not None:
        _reopen_when_over(pause)


def render(client: mani.ManiClient, pause: Pause) -> None:
    """The pop-up while the chat is paused. Closing it with the cross leaves the conversation to read, with the
    message box open: MANI reads what they send and answers with the restriction's words or an emergency response."""
    st.dialog(RESTRICTED, on_dismiss=_dismiss)(_body)(client, pause, None)


def render_support(client: mani.ManiClient, lead: str) -> None:
    """The pop-up for help shown while the chat stays open; closing it leaves the chat as it was."""
    st.dialog(SUPPORT_AVAILABLE, on_dismiss=_dismiss_support)(_body)(client, None, lead)
