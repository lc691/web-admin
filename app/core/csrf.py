"""CSRF token helpers for the signed-cookie session architecture.

Token enforcement is intentionally opt-in; callers must explicitly invoke
``require_csrf_token`` until routes are migrated in a later phase.
"""

from collections.abc import Mapping
import hmac
import secrets
from typing import Any, Optional

from fastapi import HTTPException, Request, status
from itsdangerous import BadSignature, URLSafeTimedSerializer

from app.core.config import settings
from app.core.preauth_nonce import create_preauth_nonce, consume_preauth_nonce


CSRF_SESSION_KEY = "_csrf_token"
CSRF_TOKEN_BYTES = 32
PRE_SESSION_CSRF_MAX_AGE = 600
PRE_SESSION_CSRF_COOKIE_NAME = f"{settings.AUTH_COOKIE_NAME}_preauth_csrf"

_preauth_csrf_serializer = URLSafeTimedSerializer(
    settings.SECRET_KEY,
    salt="login-pre-session-csrf-v1",
)


def generate_csrf_token() -> str:
    """Return a cryptographically random, URL-safe CSRF token."""
    return secrets.token_urlsafe(CSRF_TOKEN_BYTES)


def get_csrf_token(session_data: Any) -> Optional[str]:
    """Return the CSRF token bound to decoded session data, if present."""
    if not isinstance(session_data, Mapping):
        return None

    token = session_data.get(CSRF_SESSION_KEY)
    return token if isinstance(token, str) and token else None


def validate_csrf_token(session_data: Any, submitted_token: Any) -> bool:
    """Compare a submitted token with the active session's token safely."""
    expected = get_csrf_token(session_data)
    if (
        expected is None
        or not isinstance(submitted_token, str)
        or not submitted_token
    ):
        return False

    try:
        return hmac.compare_digest(expected, submitted_token)
    except (TypeError, ValueError):
        return False


def require_csrf_token(request: Request, submitted_token: Any) -> None:
    """Raise 403 unless the request carries a token matching its verified session.

    Authentication middleware sets both ``request.state.user`` and
    ``request.state.session_token`` only after validating the signed cookie.
    This helper is available for later route-level enforcement and is not
    installed globally in this phase.
    """
    session_data = getattr(request.state, "user", None)
    verified_session = getattr(request.state, "session_token", None)

    if (
        not isinstance(session_data, Mapping)
        or not isinstance(verified_session, str)
        or not verified_session
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )

    if not validate_csrf_token(session_data, submitted_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )


def create_preauth_csrf_token() -> tuple[str, str]:
    """Create a random login CSRF token and its signed, time-limited cookie value."""
    token = generate_csrf_token()
    signed_cookie = _preauth_csrf_serializer.dumps({"csrf_token": token})
    # Persist before issuing the form. If PostgreSQL is unavailable, fail closed.
    create_preauth_nonce(token, PRE_SESSION_CSRF_MAX_AGE)
    return token, signed_cookie


def validate_preauth_csrf_token(
    signed_cookie: Any,
    submitted_token: Any,
) -> bool:
    """Validate a login token against the signed pre-session cookie and its age."""
    if (
        not isinstance(signed_cookie, str)
        or not signed_cookie
        or not isinstance(submitted_token, str)
        or not submitted_token
    ):
        return False

    try:
        payload = _preauth_csrf_serializer.loads(
            signed_cookie,
            max_age=PRE_SESSION_CSRF_MAX_AGE,
        )
    except (BadSignature, TypeError, ValueError):
        return False

    expected = payload.get("csrf_token") if isinstance(payload, Mapping) else None
    if not isinstance(expected, str) or not expected:
        return False

    try:
        return hmac.compare_digest(expected, submitted_token)
    except (TypeError, ValueError):
        return False


def require_preauth_csrf_token(
    signed_cookie: Any,
    submitted_token: Any,
) -> None:
    """Validate and atomically consume a pre-session nonce exactly once."""
    if not validate_preauth_csrf_token(signed_cookie, submitted_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )

    # DELETE ... RETURNING is atomic across all application workers.
    # A missing row means expired, already consumed, or never issued.
    if not consume_preauth_nonce(submitted_token):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="CSRF validation failed.",
        )
