"""
Authentication module for HealBot.

Provides basic authentication functionality that can be expanded
with OAuth providers (Google, Apple) or dedicated auth services
(Auth0, Supabase Auth) in production.
"""

import hashlib
import secrets
import sqlite3
from typing import Optional, Tuple
from dataclasses import dataclass

import streamlit as st


@dataclass
class User:
    """Represents an authenticated user."""
    user_id: str
    email: str
    name: Optional[str] = None


def _hash_password(password: str, salt: str) -> str:
    """Hash a password with salt using SHA-256."""
    return hashlib.sha256((password + salt).encode()).hexdigest()


def _generate_salt() -> str:
    """Generate a random salt for password hashing."""
    return secrets.token_hex(32)


def create_users_table(conn: sqlite3.Connection) -> None:
    """Create the users table if it doesn't exist."""
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            name TEXT,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            terms_accepted BOOLEAN DEFAULT FALSE,
            privacy_accepted BOOLEAN DEFAULT FALSE
        )
    """)
    conn.commit()


def register_user(
    conn: sqlite3.Connection,
    email: str,
    password: str,
    name: Optional[str] = None
) -> Tuple[bool, str]:
    """
    Register a new user.

    Returns:
        Tuple of (success, message)
    """
    import uuid

    # Validate email format
    if not email or "@" not in email:
        return False, "Please enter a valid email address"

    # Validate password strength
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"

    salt = _generate_salt()
    password_hash = _hash_password(password, salt)
    user_id = f"user-{uuid.uuid4()}"

    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO users (user_id, email, name, password_hash, salt)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, email.lower(), name, password_hash, salt)
        )
        conn.commit()
        return True, "Registration successful! Please log in."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists"


def authenticate_user(
    conn: sqlite3.Connection,
    email: str,
    password: str
) -> Optional[User]:
    """
    Authenticate a user with email and password.

    Returns:
        User object if authentication successful, None otherwise
    """
    cursor = conn.cursor()
    cursor.execute(
        "SELECT user_id, email, name, password_hash, salt FROM users WHERE email = ?",
        (email.lower(),)
    )
    row = cursor.fetchone()

    if row is None:
        return None

    user_id, stored_email, name, stored_hash, salt = row
    provided_hash = _hash_password(password, salt)

    if provided_hash == stored_hash:
        return User(user_id=user_id, email=stored_email, name=name)

    return None


def update_consent(
    conn: sqlite3.Connection,
    user_id: str,
    terms_accepted: bool,
    privacy_accepted: bool
) -> None:
    """Update user's consent status for terms and privacy policy."""
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE users
        SET terms_accepted = ?, privacy_accepted = ?
        WHERE user_id = ?
        """,
        (terms_accepted, privacy_accepted, user_id)
    )
    conn.commit()


def get_user_consent(conn: sqlite3.Connection, user_id: str) -> Tuple[bool, bool]:
    """
    Get user's consent status.

    Returns:
        Tuple of (terms_accepted, privacy_accepted)
    """
    cursor = conn.cursor()
    cursor.execute(
        "SELECT terms_accepted, privacy_accepted FROM users WHERE user_id = ?",
        (user_id,)
    )
    row = cursor.fetchone()
    if row:
        return bool(row[0]), bool(row[1])
    return False, False


def is_authenticated() -> bool:
    """Check if user is currently authenticated."""
    return st.session_state.get("authenticated", False)


def get_current_user() -> Optional[User]:
    """Get the currently authenticated user."""
    if is_authenticated():
        return st.session_state.get("current_user")
    return None


def logout():
    """Log out the current user."""
    st.session_state.authenticated = False
    st.session_state.current_user = None
    st.session_state.page = "login"


def login_page(conn: sqlite3.Connection):
    """Display the login/registration page."""
    from healbot.ui_components import show_page_header

    show_page_header("Login", show_disclaimer=False)

    tab1, tab2 = st.tabs(["Login", "Register"])

    with tab1:
        st.subheader("Welcome Back")
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")

        if st.button("Login", key="login_btn"):
            if login_email and login_password:
                user = authenticate_user(conn, login_email, login_password)
                if user:
                    st.session_state.authenticated = True
                    st.session_state.current_user = user
                    st.session_state.patient_id = user.user_id
                    st.session_state.page = "surgery_info"
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid email or password")
            else:
                st.error("Please enter both email and password")

    with tab2:
        st.subheader("Create an Account")
        reg_name = st.text_input("Full Name (optional)", key="reg_name")
        reg_email = st.text_input("Email", key="reg_email")
        reg_password = st.text_input("Password (min 8 characters)", type="password", key="reg_password")
        reg_password_confirm = st.text_input("Confirm Password", type="password", key="reg_password_confirm")

        if st.button("Register", key="register_btn"):
            if reg_password != reg_password_confirm:
                st.error("Passwords do not match")
            elif reg_email and reg_password:
                success, message = register_user(conn, reg_email, reg_password, reg_name or None)
                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.error("Please fill in all required fields")
