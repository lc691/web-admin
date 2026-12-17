"""
PostgreSQL-backed one-time nonce store for login CSRF protection.

Security properties:
- Only SHA-256 nonce digests are stored.
- Nonces have a limited lifetime.
- Each nonce can only be consumed once.
- Consumption is atomic across concurrent application workers.
- Database failures are handled using fail-closed behavior.
"""

import hashlib
import logging

from app.core.database import get_dict_cursor
from app.utils.logger import log


# =========================================================
# EXCEPTIONS
# =========================================================

class PreauthNonceStoreError(RuntimeError):
    """
    Raised when the PostgreSQL nonce store is unavailable.

    Callers must fail closed when this exception occurs.
    """


# =========================================================
# VALIDATION
# =========================================================

def _validate_nonce(nonce: str) -> None:
    """
    Validate nonce input.
    """

    if not isinstance(nonce, str) or not nonce:
        raise ValueError("nonce must be a non-empty string")


def _validate_ttl(ttl_seconds: int) -> None:
    """
    Validate nonce lifetime.
    """

    if (
        not isinstance(ttl_seconds, int)
        or isinstance(ttl_seconds, bool)
        or ttl_seconds <= 0
    ):
        raise ValueError("ttl_seconds must be a positive integer")


# =========================================================
# HASHING
# =========================================================

def _digest(nonce: str) -> str:
    """
    Return SHA-256 digest of a nonce.

    The original nonce must never be stored in the database.
    """

    _validate_nonce(nonce)

    return hashlib.sha256(
        nonce.encode("utf-8")
    ).hexdigest()


# =========================================================
# CREATE NONCE
# =========================================================

def create_preauth_nonce(
    nonce: str,
    ttl_seconds: int,
) -> None:
    """
    Store a one-time pre-authentication nonce.

    The nonce is stored as a SHA-256 digest and committed
    before the login form is issued.

    Args:
        nonce: Original CSRF nonce.
        ttl_seconds: Nonce lifetime in seconds.

    Raises:
        ValueError: Invalid input.
        PreauthNonceStoreError: Database operation failed.
    """

    _validate_nonce(nonce)
    _validate_ttl(ttl_seconds)

    nonce_hash = _digest(nonce)

    try:
        with get_dict_cursor(commit=True) as (cursor, _conn):
            cursor.execute(
                """
                INSERT INTO portal_joki_preauth_nonce (
                    nonce_hash,
                    expires_at
                )
                VALUES (
                    %s,
                    NOW() + (%s * INTERVAL '1 second')
                )
                """,
                (
                    nonce_hash,
                    ttl_seconds,
                ),
            )

    except Exception as exc:
        log.exception(
            "Unable to create pre-authentication CSRF nonce"
        )

        raise PreauthNonceStoreError(
            "Pre-auth CSRF nonce store unavailable"
        ) from exc


# =========================================================
# CONSUME NONCE
# =========================================================

def consume_preauth_nonce(nonce: str) -> bool:
    """
    Atomically consume a valid one-time nonce.

    The nonce is accepted only when:
    - Its digest exists in the database.
    - Its expiration time has not passed.
    - It has not already been consumed.

    DELETE ... RETURNING guarantees that only one concurrent
    request can successfully consume the same nonce.

    Args:
        nonce: Original CSRF nonce.

    Returns:
        True if successfully consumed.
        False if missing, expired, or already consumed.

    Raises:
        ValueError: Invalid nonce.
        PreauthNonceStoreError: Database operation failed.
    """

    _validate_nonce(nonce)

    nonce_hash = _digest(nonce)

    try:
        with get_dict_cursor(commit=True) as (cursor, _conn):
            cursor.execute(
                """
                DELETE FROM portal_joki_preauth_nonce
                WHERE nonce_hash = %s
                  AND expires_at > NOW()
                RETURNING nonce_hash
                """,
                (nonce_hash,),
            )

            return cursor.fetchone() is not None

    except Exception as exc:
        log.exception(
            "Unable to consume pre-authentication CSRF nonce"
        )

        raise PreauthNonceStoreError(
            "Pre-auth CSRF nonce store unavailable"
        ) from exc
