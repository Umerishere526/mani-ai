# ABOUTME: The sign-in, sign-up and password-reset screen: a real Supabase account per person,
# ABOUTME: so each one sees only their own conversations. Shown until somebody is signed in.

from __future__ import annotations

from collections.abc import Callable

import client as mani
import session_store
import streamlit as st


def _start(sign_in: Callable[[], mani.Session], email: str, nickname: str = "") -> None:
    """Sign in one way or another, then start from a clean slate as that person."""
    try:
        session = sign_in()
        client = mani.ManiClient(session=session)
        if nickname.strip():
            # Before any chat starts, so the very first greeting already uses it.
            client.set_profile(nickname.strip())
    except (RuntimeError, mani.ApiError) as exc:
        st.error(str(exc))
        return
    st.session_state.clear()
    st.session_state.client = client
    st.session_state.user_id = session.user_id
    st.session_state.email = email.strip()
    # Survives a browser reload, which st.session_state does not.
    session_store.start(session, email.strip())
    st.rerun()


def render_account(role: str) -> None:
    """The sidebar's top: who is signed in, as what, and the way out."""
    st.header("Session")
    st.caption(f"backend: {mani.API_BASE_URL}")
    st.caption(f"signed in: {st.session_state.email} ({role})")
    if st.button("Sign out", use_container_width=True):
        session_store.end()
        st.session_state.clear()
        st.rerun()


def render_nickname(client: mani.ManiClient) -> None:
    """The name Mani greets them by. Sign-up is the only other place it is asked, so an account made without one,
    or signed in to, would be greeted as "Hi there" in every chat (Lolly, 2026-11-03)."""
    with st.form("nickname", enter_to_submit=True, border=False):
        current = st.session_state.get("profile_nickname")
        if current is None:
            try:
                current = client.get_profile().get("nickname") or ""
            except mani.ApiError:
                current = ""
            st.session_state.profile_nickname = current
        typed = st.text_input("Nickname, used in the greeting", value=current, max_chars=40)
        if st.form_submit_button("Save nickname", use_container_width=True) and typed.strip() != current:
            try:
                st.session_state.profile_nickname = client.set_profile(typed.strip()).get("nickname") or ""
            except mani.ApiError as exc:
                st.error(str(exc))
            else:
                st.caption("Saved. The greeting of your next new conversation uses it.")


def render_login() -> None:
    st.title("🧠 Mani chat tester")
    sign_in_tab, sign_up_tab, reset_tab = st.tabs(["Sign in", "Sign up", "Forgot password"])

    with sign_in_tab, st.form("sign_in", enter_to_submit=False):
        email = st.text_input("Email", key="sign_in_email")
        password = st.text_input("Password", type="password", key="sign_in_password")
        if st.form_submit_button("Sign in", use_container_width=True, type="primary"):
            _start(lambda: mani.sign_in_with_password(email, password), email)

    with sign_up_tab, st.form("sign_up", enter_to_submit=False):
        email = st.text_input("Email", key="sign_up_email")
        password = st.text_input("Password", type="password", key="sign_up_password")
        nickname = st.text_input("Nickname (optional, used in the greeting)", key="sign_up_nickname")
        if st.form_submit_button("Create account", use_container_width=True, type="primary"):
            _start(lambda: mani.sign_up(email, password), email, nickname)

    with reset_tab, st.form("reset_password", enter_to_submit=False):
        email = st.text_input("Email", key="reset_email")
        password = st.text_input("New password", type="password", key="reset_password")
        again = st.text_input("New password again", type="password", key="reset_password_again")
        if st.form_submit_button("Set new password", use_container_width=True, type="primary"):
            if password != again:
                st.error("Those two passwords are not the same.")
            elif len(password) < 8:
                # minimum_password_length in backend/supabase/config.toml; caught here so the error names the rule.
                st.error("A password needs at least eight characters.")
            else:
                _start(lambda: mani.reset_password(email, password), email)
