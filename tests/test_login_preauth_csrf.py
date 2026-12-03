import re
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.csrf import create_preauth_csrf_token, validate_preauth_csrf_token
from app.routers.auth import router as auth_router


class LoginPreSessionCsrfTests(unittest.TestCase):
    def setUp(self):
        self.client = self._new_client()

    @staticmethod
    def _new_client():
        app = FastAPI()
        app.include_router(auth_router)
        return TestClient(app)

    def tearDown(self):
        self.client.close()

    @staticmethod
    def _csrf_token(response):
        match = re.search(
            r'<input[^>]+name="csrf_token"[^>]+value="([^"]*)"',
            response.text,
        )
        return match.group(1) if match else None

    @staticmethod
    def _credentials(csrf_token=None):
        data = {"username": "account-name", "password": "submitted-password"}
        if csrf_token is not None:
            data["csrf_token"] = csrf_token
        return data

    def _get_preauth(self, client=None):
        client = client or self.client
        response = client.get("/login")
        self.assertEqual(response.status_code, 200)
        token = self._csrf_token(response)
        if not token:
            self.fail("login page should render a pre-session token")
        return token, response

    def _assert_auth_not_called(self, client, token=None):
        with (
            patch("app.routers.auth.authenticate_admin") as admin_auth,
            patch("app.routers.auth.authenticate_joki") as joki_auth,
        ):
            response = client.post(
                "/login",
                data=self._credentials(token),
                follow_redirects=False,
            )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json(), {"detail": "CSRF validation failed."})
        admin_auth.assert_not_called()
        joki_auth.assert_not_called()
        return response

    def test_get_login_issues_signed_cookie_and_hidden_token(self):
        token, response = self._get_preauth()

        self.assertEqual(self._csrf_token(response), token)
        cookie_names = list(response.cookies.keys())
        self.assertEqual(len(cookie_names), 1)
        cookie = response.cookies.get(cookie_names[0])
        self.assertTrue(cookie)
        self.assertNotIn(token, str(response.url))

        set_cookie = response.headers.get("set-cookie", "").lower()
        self.assertIn("httponly", set_cookie)
        self.assertIn(f"samesite={settings.AUTH_COOKIE_SAMESITE.lower()}", set_cookie)
        self.assertEqual("secure" in set_cookie, settings.AUTH_COOKIE_SECURE)
        self.assertIn("max-age=600", set_cookie)

    def test_login_form_escapes_backend_token(self):
        with patch(
            "app.routers.auth.create_preauth_csrf_token",
            return_value=("<token&value>", "signed-cookie-value"),
            create=True,
        ):
            response = self.client.get("/login")

        self.assertEqual(response.status_code, 200)
        self.assertIn("value=\"&lt;token&amp;value&gt;\"", response.text)
        self.assertNotIn('value="<token&value>"', response.text)

    def test_missing_token_is_rejected_before_authentication(self):
        self._get_preauth()
        response = self._assert_auth_not_called(self.client)
        self.assertNotIn("csrf_token", str(response.url))

    def test_wrong_token_is_rejected_before_authentication(self):
        self._get_preauth()
        self._assert_auth_not_called(self.client, "wrong-token-value")

    def test_token_without_its_preauth_cookie_is_rejected(self):
        token, _ = self._get_preauth()
        self.client.cookies.clear()
        self._assert_auth_not_called(self.client, token)

    def test_token_from_another_browser_cookie_is_rejected(self):
        first_client = self._new_client()
        second_client = self._new_client()
        try:
            first_token, _ = self._get_preauth(first_client)
            self._get_preauth(second_client)
            self._assert_auth_not_called(second_client, first_token)
        finally:
            first_client.close()
            second_client.close()

    def test_signed_cookie_is_required_even_when_token_is_well_formed(self):
        token, signed_cookie = create_preauth_csrf_token()

        self.assertTrue(validate_preauth_csrf_token(signed_cookie, token))
        self.assertFalse(validate_preauth_csrf_token(signed_cookie + "tampered", token))
        self.assertFalse(validate_preauth_csrf_token("unsigned-cookie-value", token))

    def test_expired_preauth_cookie_is_rejected_before_authentication(self):
        token, _ = self._get_preauth()
        with patch("app.core.csrf.PRE_SESSION_CSRF_MAX_AGE", -1, create=True):
            self._assert_auth_not_called(self.client, token)

    def test_admin_login_rotates_to_fresh_auth_session_and_clears_preauth_cookie(self):
        csrf_token, _ = self._get_preauth()
        expected_session = {
            "user_id": 1,
            "username": "account-name",
            "role": "admin",
        }
        with (
            patch("app.routers.auth.authenticate_admin", return_value=True),
            patch("app.routers.auth.authenticate_joki") as joki_auth,
            patch("app.routers.auth.create_session", return_value="fresh-auth-cookie") as create_session,
        ):
            response = self.client.post(
                "/login",
                data=self._credentials(csrf_token),
                follow_redirects=False,
            )

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["location"], "/admin/")
        joki_auth.assert_not_called()
        self.assertEqual(create_session.call_count, 1)
        claims = create_session.call_args.args[0]
        self.assertEqual(claims["user_id"], expected_session["user_id"])
        self.assertEqual(claims["username"], expected_session["username"])
        self.assertEqual(claims["role"], expected_session["role"])
        self.assertNotIn("csrf_token", claims)
        self.assertIn("fresh-auth-cookie", response.headers.get("set-cookie", ""))
        self.assertTrue(
            any(
                cookie.name == settings.AUTH_COOKIE_NAME
                and cookie.value == "fresh-auth-cookie"
                for cookie in self.client.cookies.jar
            )
        )
        self.assertIn("max-age=0", response.headers.get("set-cookie", "").lower())
        self.assertNotIn(csrf_token, response.headers.get("location", ""))
        self.assertNotIn(csrf_token, response.text)

        with (
            patch("app.routers.auth.authenticate_admin") as admin_auth,
            patch("app.routers.auth.authenticate_joki") as joki_auth,
        ):
            replay = self.client.post(
                "/login",
                data=self._credentials(csrf_token),
                follow_redirects=False,
            )
        self.assertEqual(replay.status_code, 403)
        admin_auth.assert_not_called()
        joki_auth.assert_not_called()

    def test_joki_login_uses_same_preauth_validation_and_keeps_redirect(self):
        csrf_token, _ = self._get_preauth()
        with (
            patch("app.routers.auth.authenticate_admin", return_value=False),
            patch(
                "app.routers.auth.authenticate_joki",
                return_value={"id": 23, "kode": "J-23", "nama": "Joki User"},
            ),
            patch("app.routers.auth.create_session", return_value="fresh-joki-cookie") as create_session,
        ):
            response = self.client.post(
                "/login",
                data=self._credentials(csrf_token),
                follow_redirects=False,
            )

        self.assertEqual(response.status_code, 303)
        self.assertEqual(response.headers["location"], "/joki/dashboard")
        claims = create_session.call_args.args[0]
        self.assertEqual(claims["role"], "joki")
        self.assertEqual(claims["joki_id"], 23)
        self.assertIn("fresh-joki-cookie", response.headers.get("set-cookie", ""))
        self.assertIn("max-age=0", response.headers.get("set-cookie", "").lower())

    def test_invalid_credentials_still_redirect_with_existing_error_message(self):
        csrf_token, _ = self._get_preauth()
        with (
            patch("app.routers.auth.authenticate_admin", return_value=False),
            patch("app.routers.auth.authenticate_joki", return_value=None),
            patch("app.routers.auth.log.info") as auth_info,
            patch("app.routers.auth.log.warning") as auth_warning,
        ):
            response = self.client.post(
                "/login",
                data=self._credentials(csrf_token),
                follow_redirects=False,
            )

        log_calls = auth_info.call_args_list + auth_warning.call_args_list
        self.assertTrue(log_calls)
        self.assertTrue(all(csrf_token not in repr(call) for call in log_calls))
        self.assertEqual(response.status_code, 303)
        location = response.headers["location"]
        self.assertTrue(location.startswith("/login?error=Invalid"))
        self.assertIn("credentials", location)
        followup = self.client.get(location)
        self.assertEqual(followup.status_code, 200)
        self.assertIn("Invalid credentials", followup.text)
        self.assertTrue(self._csrf_token(followup))

    def test_invalid_csrf_response_does_not_echo_token(self):
        self._get_preauth()
        token = "unique-invalid-csrf-marker-1847"
        response = self._assert_auth_not_called(self.client, token)
        self.assertNotIn(token, response.text)
        self.assertNotIn(token, response.headers.get("location", ""))


if __name__ == "__main__":
    unittest.main()
