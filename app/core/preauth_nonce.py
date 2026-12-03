"""PostgreSQL-backed one-time nonce store for login CSRF."""

import hashlib
import logging

from app.core.database import get_dict_cursor

logger = logging.getLogger(__name__)


class PreauthNonceStoreError(RuntimeError):
    """The nonce store failed; callers must fail closed."""


def _digest(nonce: str) -> str:
    if not isinstance(nonce, str) or not nonce:
        raise ValueError("nonce must be a non-empty string")
    return hashlib.sha256(nonce.encode("utf-8")).hexdigest()


def create_preauth_nonce(nonce: str, ttl_seconds: int) -> None:
    """Store only a digest and commit it before the login form is issued."""
    if ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be positive")
    try:
        with get_dict_cursor(commit=True) as (cursor, _conn):
            cursor.execute(
                """
                INSERT INTO portal_joki_preauth_nonce (nonce_hash, expires_at)
                VALUES (%s, NOW() + (%s * INTERVAL '1 second'))
                """,
                (_digest(nonce), ttl_seconds),
            )
    except Exception as exc:
        logger.exception("Unable to create pre-auth CSRF nonce")
        raise PreauthNonceStoreError("Pre-auth CSRF nonce store unavailable") from exc


def consume_preauth_nonce(nonce: str) -> bool:
    """Atomically delete one valid nonce; only one concurrent request succeeds."""
    try:
        with get_dict_cursor(commit=True) as (cursor, _conn):
            cursor.execute(
                """
                DELETE FROM portal_joki_preauth_nonce
                WHERE nonce_hash = %s AND expires_at > NOW()
                RETURNING nonce_hash
                """,
                (_digest(nonce),),
            )
            return cursor.fetchone() is not None
    except Exception as exc:
        logger.exception("Unable to consume pre-auth CSRF nonce")
        raise PreauthNonceStoreError("Pre-auth CSRF nonce store unavailable") from exc
