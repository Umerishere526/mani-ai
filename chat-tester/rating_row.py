# ABOUTME: The 👍/👎 row under a library exercise or one of Mani's replies: a tap saves at once, then an optional
# ABOUTME: one-line reason and Submit. Runs as a fragment, so rating never reruns the page.

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import client as mani
import requests
import streamlit as st

# st.feedback's thumbs: 0 is 👎, 1 is 👍.
RATINGS = ("down", "up")
PLACEHOLDER = "[Optional] Please provide an explanation"
# The backend's limit, so the field stops there rather than the save being refused.
MAX_REASON = 1000
NOT_SAVED = "Your rating couldn't be saved. Try again."
THANKS = "Thanks for your feedback."

# Saves a rating ("up" or "down") with an optional reason and returns what was stored; clears one.
Rate = Callable[..., dict[str, Any]]
Clear = Callable[[str], None]


def _refused(exc: Exception) -> str:
    error = (exc.body.get("error") or {}) if isinstance(exc, mani.ApiError) else {}
    return error.get("message") or NOT_SAVED


def _changed(item: dict[str, Any], keys: tuple[str, str], rate: Rate, clear: Clear) -> None:
    """Saves the thumb just tapped, or clears it when the same thumb was tapped again. A new thumb starts with no
    reason, since any earlier one was about the other rating."""
    thumb, reason = keys
    choice = st.session_state[thumb]
    try:
        if choice is None:
            clear(item["id"])
            item["feedback"] = None
        else:
            item["feedback"] = rate(item["id"], RATINGS[choice])
        st.session_state.pop(reason, None)
    except (mani.ApiError, requests.exceptions.RequestException) as exc:
        stored = item.get("feedback")
        st.session_state[thumb] = RATINGS.index(stored["rating"]) if stored else None
        st.toast(_refused(exc))


def _submit(item: dict[str, Any], reason_key: str, rate: Rate) -> None:
    # Sent as typed: the backend cleans it, and nothing left means no reason.
    reason = st.session_state.get(reason_key) or None
    try:
        item["feedback"] = rate(item["id"], item["feedback"]["rating"], reason)
    except (mani.ApiError, requests.exceptions.RequestException) as exc:
        st.toast(_refused(exc))
    else:
        st.toast(THANKS)


@st.fragment
def rating_row(item: dict[str, Any], prefix: str, rate: Rate, clear: Clear) -> None:
    """`item` has an `id` and the stored `feedback`, or none; `prefix` keeps each kind's widgets apart."""
    thumb, reason = f"{prefix}_rating_{item['id']}", f"{prefix}_reason_{item['id']}"
    stored = item.get("feedback")
    # The stored rating seeds the widget once; after that the widget's own state is the truth.
    default = None if thumb in st.session_state or not stored else RATINGS.index(stored["rating"])
    with st.container(horizontal=True, vertical_alignment="center"):
        st.feedback("thumbs", key=thumb, default=default, on_change=_changed, args=(item, (thumb, reason), rate, clear))
        if item.get("feedback"):
            st.text_input(
                "Why", value=item["feedback"].get("reason") or "", key=reason, placeholder=PLACEHOLDER,
                max_chars=MAX_REASON, label_visibility="collapsed",
            )
            st.button("Submit", key=f"{prefix}_submit_{item['id']}", type="tertiary", on_click=_submit,
                      args=(item, reason, rate))
