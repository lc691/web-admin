import base64
import unittest
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from itsdangerous import BadSignature
from starlette.requests import Request

from app.core.auth import create_session, read_session, serializer
from app.core.csrf import (
    CSRF_SESSION_KEY,
    generate_csrf_token,
    get_csrf_token,
    require_csrf_token,
    validate_csrf_token,
)


class CsrfSessionBindingTests(unittest.TestCase):
    def _session(self, username="csrf-test-user", **extra):
        claims = {"username": username, **extra}
        return read_session(create_session(claims))

    def test_new_signed_session_contains_a_cryptographically_strong_token(self):
        session = self._session()
        token = get_csrf_token(session)

        self.assertIsInstance(token, str)
        if token is None:
            self.fail("new session should contain a CSRF token")
        decoded = base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))
        self.assertGreaterEqual(len(decoded), 32)

    def test_token_generation_uses_independent_random_values(self):
        first = generate_csrf_token()
        second = generate_csrf_token()

        self.assertNotEqual(first, second)

    def test_different_sessions_receive_different_tokens(self):
        first = self._session("same-user")
        second = self._session("same-user")

        self.assertNotEqual(get_csrf_token(first), get_csrf_token(second))

    def test_tampered_signed_session_is_rejected(self):
        session_token = create_session({"username": "csrf-test-user"})
        replacement = "A" if session_token[0] != "A" else "B"
        tampered_token = replacement + session_token[1:]

        with self.assertRaises(BadSignature):
            read_session(tampered_token)

    def test_session_token_is_accepted(self):
        session = self._session()

        self.assertTrue(validate_csrf_token(session, get_csrf_token(session)))

    def test_empty_or_wrong_token_is_rejected(self):
        session = self._session()

        self.assertFalse(validate_csrf_token(session, ""))
        self.assertFalse(validate_csrf_token(session, None))
        self.assertFalse(validate_csrf_token(session, "incorrect-token"))
        self.assertFalse(validate_csrf_token(session, "non-ascii-☃"))

    def test_token_from_another_session_is_rejected(self):
        first = self._session("joki-a")
        second = self._session("joki-b")

        self.assertFalse(validate_csrf_token(first, get_csrf_token(second)))

    def test_session_without_csrf_claim_is_rejected(self):
        legacy_payload = {
            "username": "legacy-user",
            "role": "joki",
            "exp": (datetime.now(timezone.utc) + timedelta(minutes=5)).timestamp(),
        }
        legacy_session = read_session(serializer.dumps(legacy_payload))
        candidate = generate_csrf_token()

        self.assertEqual(legacy_session["username"], "legacy-user")
        self.assertIsNone(get_csrf_token(legacy_session))
        self.assertFalse(validate_csrf_token(legacy_session, candidate))

    def test_refresh_preserves_token_and_existing_authentication_claims(self):
        original = self._session("joki-a", role="joki", joki_id=41)
        refreshed = read_session(create_session(original))

        self.assertEqual(get_csrf_token(refreshed), get_csrf_token(original))
        self.assertEqual(refreshed["username"], "joki-a")
        self.assertEqual(refreshed["role"], "joki")
        self.assertEqual(refreshed["joki_id"], 41)

    def test_central_enforcement_checks_the_current_verified_session(self):
        session = self._session()
        request = Request({
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST",
            "scheme": "https",
            "path": "/test",
            "raw_path": b"/test",
            "query_string": b"",
            "headers": [],
            "client": ("testclient", 12345),
            "server": ("testserver", 443),
        })
        request.state.user = session
        request.state.session_token = "verified-session-marker"

        self.assertIsNone(require_csrf_token(request, get_csrf_token(session)))
        with self.assertRaises(HTTPException) as raised:
            require_csrf_token(request, "wrong-token")
        self.assertEqual(raised.exception.status_code, 403)

        request.state.user = {"username": "legacy-user"}
        with self.assertRaises(HTTPException) as missing_token:
            require_csrf_token(request, generate_csrf_token())
        self.assertEqual(missing_token.exception.status_code, 403)

        request.state.user = session
        request.state.session_token = None
        with self.assertRaises(HTTPException) as missing_session:
            require_csrf_token(request, get_csrf_token(session))
        self.assertEqual(missing_session.exception.status_code, 403)

    def test_authentication_claims_remain_readable_from_signed_session(self):
        session = self._session("admin-user", role="admin", user_id=5)

        self.assertEqual(session["username"], "admin-user")
        self.assertEqual(session["role"], "admin")
        self.assertEqual(session["user_id"], 5)
        self.assertTrue(session[CSRF_SESSION_KEY])


if __name__ == "__main__":
    unittest.main()
