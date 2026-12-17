"""
CSRF protection utilities for signed-cookie session authentication.

Supports:
- Session-bound CSRF tokens.
- Pre-authentication CSRF tokens for login.
- One-time nonce validation through PostgreSQL.

CSRF enforcement is intentionally opt-in.
Routes must explicitly invoke the appropriate validation helper.
"""

from collections.abc import Mapping
from typing import Any, Optional

import hmac
import secrets

from fastapi import HTTPException, Request, status
from itsdangerous import BadSignature, URLSafeTimedSerializer

from app.core.config import settings
from app.core.preauth_nonce import (
    create_preauth_nonce,
    consume_preauth_nonce,
)


# =========================================================
# CONFIGURATION
# =========================================================

CSRF_SESSION_KEY = "_csrf_token"

CSRF_TOKEN_BYTES = 32

PRE_SESSION_CSRF_MAX_AGE = 600

PRE_SESSION_CSRF_COOKIE_NAME = (
    f"{settings.AUTH_COOKIE_NAME}_preauth_csrf"
)

_preauth_csrf_serializer = URLSafeTimedSerializer(
    settings.SECRET_KEY,
    salt="login-pre-session-csrf-v1",
)


# =========================================================
# EXCEPTIONS
# =========================================================

def _csrf_error() -> HTTPException:
    """
    Return a consistent CSRF validation exception.
    """

    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="CSRF validation failed.",
    )


# =========================================================
# TOKEN GENERATION
# =========================================================

def generate_csrf_token() -> str:
    """
    Generate a cryptographically secure CSRF token.

    Returns:
        URL-safe random token.
    """

    return secrets.token_urlsafe(CSRF_TOKEN_BYTES)


def get_csrf_token(session_data: Any) -> Optional[str]:
    """
    Extract the CSRF token from decoded session data.

    Args:
        session_data: Decoded session payload.

    Returns:
        CSRF token or None.
    """

    if not isinstance(session_data, Mapping):
        return None

    token = session_data.get(CSRF_SESSION_KEY)

    if not isinstance(token, str) or not token:
        return None

    return token


# =========================================================
# SESSION CSRF VALIDATION
# =========================================================

def validate_csrf_token(
    session_data: Any,
    submitted_token: Any,
) -> bool:
    """
    Validate a submitted token against the active session.

    Uses constant-time comparison to reduce timing attacks.
    """

    expected_token = get_csrf_token(session_data)

    if (
        expected_token is None
        or not isinstance(submitted_token, str)
        or not submitted_token
    ):
        return False

    try:
        return hmac.compare_digest(
            expected_token,
            submitted_token,
        )

    except (TypeError, ValueError):
        return False


def require_csrf_token(
    request: Request,
    submitted_token: Any,
) -> None:
    """
    Require a valid CSRF token bound to the verified session.

    Authentication middleware must set:
    - request.state.user
    - request.state.session_token

    Raises:
        HTTPException 403 if validation fails.
    """

    session_data = getattr(
        request.state,
        "user",
        None,
    )

    session_token = getattr(
        request.state,
        "session_token",
        None,
    )

    # Ensure the request has an authenticated session.
    if (
        not isinstance(session_data, Mapping)
        or not isinstance(session_token, str)
        or not session_token
    ):
        raise _csrf_error()

    if not validate_csrf_token(
        session_data,
        submitted_token,
    ):
        raise _csrf_error()


# =========================================================
# PRE-AUTHENTICATION CSRF
# =========================================================

def create_preauth_csrf_token() -> tuple[str, str]:
    """
    Create a pre-authentication CSRF token.

    Process:
    1. Generate a random token.
    2. Sign the token using itsdangerous.
    3. Persist its nonce in PostgreSQL.
    4. Return the raw token and signed cookie value.

    Returns:
        Tuple containing (csrf_token, signed_cookie).

    Raises:
        Database-related exceptions if nonce persistence fails.
    """

    token = generate_csrf_token()

    signed_cookie = _preauth_csrf_serializer.dumps({
        "csrf_token": token,
    })

    # Persist nonce before issuing the token.
    # Fail closed if PostgreSQL is unavailable.
    create_preauth_nonce(
        token,
        PRE_SESSION_CSRF_MAX_AGE,
    )

    return token, signed_cookie


def validate_preauth_csrf_token(
    signed_cookie: Any,
    submitted_token: Any,
) -> bool:
    """
    Validate a pre-authentication CSRF token.

    Checks:
    - Input types.
    - Signed cookie signature.
    - Cookie expiration.
    - Token equality.
    """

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

    if not isinstance(payload, Mapping):
        return False

    expected_token = payload.get("csrf_token")

    if not isinstance(expected_token, str) or not expected_token:
        return False

    try:
        return hmac.compare_digest(
            expected_token,
            submitted_token,
        )

    except (TypeError, ValueError):
        return False


def require_preauth_csrf_token(
    signed_cookie: Any,
    submitted_token: Any,
) -> None:
    """
    Validate and atomically consume a pre-authentication nonce.

    The nonce can only be successfully consumed once.

    Raises:
        HTTPException 403 if validation fails or nonce
        has already expired or been consumed.
    """

    if not validate_preauth_csrf_token(
        signed_cookie,
        submitted_token,
    ):
        raise _csrf_error()

    # Atomic database consumption.
    # A missing nonce means expired, consumed, or never issued.
    consumed = consume_preauth_nonce(
        submitted_token,
    )

    if not consumed:
        raise _csrf_error()
