
import os

import streamlit as st
from supabase import create_client


def get_supabase_client():
    """Create a Supabase client using environment variables."""

    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_KEY", "").strip()

    if not url or not key:
        raise ValueError(
            "Supabase credentials are missing. Check your .env file."
        )

    client = create_client(url, key)

    # Restore this browser session after Streamlit reruns.
    access_token = st.session_state.get("access_token")
    refresh_token = st.session_state.get("refresh_token")

    if access_token and refresh_token:
        client.auth.set_session(access_token, refresh_token)

    return client


def register_user(name, email, password):
    """Register a new user with Supabase Auth."""

    client = get_supabase_client()

    response = client.auth.sign_up(
        {
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "full_name": name
                }
            }
        }
    )

    if response.session:
        st.session_state["access_token"] = response.session.access_token
        st.session_state["refresh_token"] = response.session.refresh_token

    return response


def login_user(email, password):
    """Authenticate an existing user."""

    client = get_supabase_client()

    response = client.auth.sign_in_with_password(
        {
            "email": email,
            "password": password
        }
    )

    if response.session:
        st.session_state["access_token"] = response.session.access_token
        st.session_state["refresh_token"] = response.session.refresh_token

    return response


def logout_user():
    """Sign out the current user."""

    try:
        if st.session_state.get("access_token"):
            client = get_supabase_client()
            client.auth.sign_out(scope="local")
    finally:
        st.session_state.pop("access_token", None)
        st.session_state.pop("refresh_token", None)
        st.session_state.pop("user", None)
        st.session_state.pop("resume_analyzed", None)
        st.session_state.pop("ai_report", None)
