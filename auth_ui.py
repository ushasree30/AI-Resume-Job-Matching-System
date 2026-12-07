import streamlit as st

from auth import login_user, register_user


def _show_technical_error(error):
    """Show a useful error without displaying a traceback."""
    with st.expander("Technical details (for troubleshooting)"):
        st.code(f"{type(error).__name__}: {error}")
        st.caption(
            "Before sharing this message, check that it does not contain "
            "a password, API key, access token, or other secret."
        )


def show_auth_page():
    st.markdown(
        """
        <style>
        .main {
            background-color: #f5f7fb;
        }
        .auth-title {
            text-align: center;
            color: #243b64;
            font-size: 36px;
            font-weight: 700;
        }
        .auth-subtitle {
            text-align: center;
            color: #64748b;
            font-size: 16px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="auth-title">ResumeAI</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="auth-subtitle">'
        "Your AI-powered career and resume companion"
        "</div>",
        unsafe_allow_html=True,
    )
    st.write("")

    left, center, right = st.columns([1, 1.2, 1])

    with center:
        st.markdown("### Welcome")
        login_tab, register_tab = st.tabs(["Sign In", "Create Account"])

        # -----------------------------
        # SIGN IN
        # -----------------------------
        with login_tab:
            st.subheader("Sign in to your account")

            with st.form("login_form"):
                login_email = st.text_input(
                    "Email address",
                    key="login_email",
                )
                login_password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password",
                )
                login_submitted = st.form_submit_button(
                    "Sign In",
                    use_container_width=True,
                )

            if login_submitted:
                if not login_email.strip() or not login_password:
                    st.warning("Enter your email and password.")
                else:
                    try:
                        response = login_user(
                            login_email.strip().lower(),
                            login_password,
                        )

                        if response.user and response.session:
                            st.session_state["user"] = {
                                "id": response.user.id,
                                "email": response.user.email,
                            }
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.warning(
                                "A login session was not returned. Check "
                                "whether you have confirmed your email address."
                            )
                    except Exception as error:
                        error_message = str(error).lower()
                        if "confirm" in error_message or "not confirmed" in error_message:
                            st.warning(
                                "Your email address may not be confirmed yet. "
                                "Open the confirmation email from Supabase, "
                                "confirm your account, and then sign in again."
                            )
                        else:
                            st.error("Login failed. See the technical details below.")
                        _show_technical_error(error)

        # -----------------------------
        # CREATE ACCOUNT
        # -----------------------------
        with register_tab:
            st.subheader("Create your free account")

            with st.form("register_form"):
                full_name = st.text_input(
                    "Full name",
                    key="register_name",
                )
                register_email = st.text_input(
                    "Email address",
                    key="register_email",
                )
                register_password = st.text_input(
                    "Create password",
                    type="password",
                    key="register_password",
                )
                confirm_password = st.text_input(
                    "Confirm password",
                    type="password",
                    key="confirm_password",
                )
                register_submitted = st.form_submit_button(
                    "Create Account",
                    use_container_width=True,
                )

            if register_submitted:
                clean_name = full_name.strip()
                clean_email = register_email.strip().lower()

                if not clean_name or not clean_email or not register_password:
                    st.warning("Please complete all fields.")
                elif "@" not in clean_email or "." not in clean_email.rsplit("@", 1)[-1]:
                    st.warning("Enter a valid email address.")
                elif register_password != confirm_password:
                    st.error("Passwords do not match.")
                elif len(register_password) < 8:
                    st.warning("Password must contain at least 8 characters.")
                else:
                    try:
                        response = register_user(
                            clean_name,
                            clean_email,
                            register_password,
                        )

                        if response.user and response.session:
                            st.session_state["user"] = {
                                "id": response.user.id,
                                "email": response.user.email,
                            }
                            st.success("Account created and signed in successfully!")
                            st.rerun()

                        elif response.user:
                            # With Supabase email confirmation enabled, a user
                            # can be created successfully without a session.
                            identities = getattr(response.user, "identities", None)
                            if identities == []:
                                st.warning(
                                    "An account with this email may already exist. "
                                    "Use the Sign In tab, or request a password reset."
                                )
                            else:
                                st.success(
                                    "Your account was created. Check your email "
                                    "for the Supabase confirmation link. After "
                                    "confirming your email, return to ResumeAI "
                                    "and sign in."
                                )

                        else:
                            st.error(
                                "Supabase did not return a user record. "
                                "Check the project email-auth settings and try again."
                            )

                    except Exception as error:
                        st.error("Registration could not be completed.")
                        _show_technical_error(error)

    st.write("")
    st.caption(
        "Your resume data should be handled securely. "
        "Only upload documents you are comfortable sharing."
    )
