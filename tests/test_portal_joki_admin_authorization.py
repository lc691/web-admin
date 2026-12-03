import logging
import re
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import DatabasePool
from app.core.middleware import setup_middleware
from app.portal_joki.admin import router as portal_joki_admin_router
from app.portal_joki.joki import router as portal_joki_joki_router


_DEFAULT_CSRF_HEADER = object()


class _PrivatePolicy:
    @staticmethod
    def is_public(path):
        return False


class PortalJokiAdminAuthorizationTests(unittest.TestCase):
    """Exercise active Portal Joki routes through the real auth middleware."""

    CSRF_PROTECTED_POST_ROUTES = {
        "/admin/portal-joki/catatan/add",
        "/admin/portal-joki/catatan/edit/{catatan_id}",
        "/admin/portal-joki/catatan/delete/{catatan_id}",
        "/admin/portal-joki/kloter/add",
        "/admin/portal-joki/kloter/edit/{kloter_id}",
        "/admin/portal-joki/kloter/toggle/{kloter_id}",
        "/admin/portal-joki/kloter/delete/{kloter_id}",
        "/admin/portal-joki/kloter/bulk-delete",
        "/admin/portal-joki/kloter/bulk-status",
        "/admin/portal-joki/penugasan/create",
        "/admin/portal-joki/penugasan/{penugasan_id}/update",
        "/admin/portal-joki/penugasan/{penugasan_id}/delete",
        "/admin/portal-joki/joki/create",
        "/admin/portal-joki/joki/{joki_id}/update",
        "/admin/portal-joki/joki/{joki_id}/deactivate",
        "/admin/portal-joki/joki/{joki_id}/restore",
        "/admin/portal-joki/joki/{joki_id}/reset-password",
    }
    CSRF_HEADER_PROTECTED_METHODS = {
        ("POST", "/admin/portal-joki/catatan/bulk-delete"),
        ("PUT", "/admin/portal-joki/joki/{joki_id}/update"),
        ("PATCH", "/admin/portal-joki/joki/{joki_id}/update"),
        ("POST", "/admin/portal-joki/holiday/create"),
        ("POST", "/admin/portal-joki/holiday/update"),
        ("POST", "/admin/portal-joki/holiday/delete"),
        ("POST", "/admin/portal-joki/holiday/bulk-delete"),
        ("POST", "/admin/portal-joki/penugasan/{penugasan_id}/status"),
        ("POST", "/admin/portal-joki/review/{review_id}/approve"),
        ("POST", "/admin/portal-joki/review/{review_id}/reject"),
        ("POST", "/admin/portal-joki/review/{review_id}/comment"),
    }
    EXPECTED_UNENFORCED_POST_ROUTES = {
        # Read-only dashboard refresh; not a data mutation.
        "/admin/portal-joki/dashboard/refresh",
    }
    EXPECTED_UNENFORCED_NON_POST_METHODS = set()

    @classmethod
    def setUpClass(cls):
        cls._previous_disable = logging.root.manager.disable
        logging.disable(logging.CRITICAL)

    @classmethod
    def tearDownClass(cls):
        logging.disable(cls._previous_disable)

    def setUp(self):
        self.app = FastAPI()
        setup_middleware(self.app)
        self.app.include_router(
            portal_joki_admin_router,
            prefix="/admin/portal-joki",
        )
        self.app.include_router(portal_joki_joki_router)

        self._policy_patch = patch(
            "app.core.middleware.get_policy",
            return_value=_PrivatePolicy(),
        )
        self._session_patch = patch(
            "app.core.middleware.read_session",
            side_effect=self._read_test_session,
        )
        self._db_patch = patch.object(
            DatabasePool,
            "get_connection",
            side_effect=AssertionError("Tests must not access a database"),
        )
        self._policy_patch.start()
        self._session_patch.start()
        self._db_mock = self._db_patch.start()
        self.addCleanup(self._policy_patch.stop)
        self.addCleanup(self._session_patch.stop)
        self.addCleanup(self._db_patch.stop)

        self.client = TestClient(self.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    @staticmethod
    def _read_test_session(token):
        sessions = {
            "admin-test-session": {
                "username": "test-admin",
                "user_id": 1,
                "role": "admin",
                "_csrf_token": "csrf-admin-test",
            },
            "admin-other-test-session": {
                "username": "test-admin",
                "user_id": 1,
                "role": "admin",
                "_csrf_token": "csrf-other-session",
            },
            "admin-legacy-test-session": {
                "username": "test-admin",
                "user_id": 1,
                "role": "admin",
            },
            "joki-test-session": {
                "username": "test-joki",
                "user_id": 2,
                "joki_id": 2,
                "id": 2,
                "kode": "JOKI-TEST",
                "nama": "Joki Test",
                "role": "joki",
            },
        }
        if token not in sessions:
            raise ValueError("Unknown test session")
        return sessions[token]

    def _all_admin_route_objects(self):
        prefix = "/admin/portal-joki"
        return [
            route
            for route in self.app.routes
            if getattr(route, "path", "").startswith(prefix)
        ]

    def _admin_route_methods(self):
        entries = []
        for route in self._all_admin_route_objects():
            path = getattr(route, "path", "")
            for method in getattr(route, "methods", set()):
                if method in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
                    entries.append((method, path))
        return sorted(set(entries))

    def _affected_admin_route_methods(self):
        prefixes = (
            "/admin/portal-joki/catatan/",
            "/admin/portal-joki/kloter/",
            "/admin/portal-joki/rekap/",
        )
        return sorted(
            {
                (method, path)
                for route in self._all_admin_route_objects()
                for path in [getattr(route, "path", "")]
                if path.startswith(prefixes)
                for method in getattr(route, "methods", set())
                if method in {"GET", "POST", "PUT", "PATCH", "DELETE"}
            }
        )

    def _concrete_path(self, path):
        return re.sub(r"\{[^{}]+\}", "1", path)

    def _request_as(
        self,
        role,
        method,
        path,
        csrf_token: str | None = "csrf-admin-test",
        csrf_header=_DEFAULT_CSRF_HEADER,
    ):
        self.client.cookies.clear()
        token = {
            "admin": "admin-test-session",
            "admin-other": "admin-other-test-session",
            "admin-legacy": "admin-legacy-test-session",
            "joki": "joki-test-session",
        }.get(role)
        if token:
            self.client.cookies.set(settings.AUTH_COOKIE_NAME, token)
        data = {
            "tanggal": "2026-12-02",
            "joki_id": "1",
            "kloter_id": "1",
            "jumlah_judul": "1",
            "keterangan": "uji",
            "kode": "K-TEST",
            "nama": "Kloter Test",
            "urutan": "1",
            "aktif": "true",
            "target_judul": "1",
            "absen_awal": "1",
            "absen_akhir": "1",
            "instruksi": "Instruksi pengujian",
            "ids": "1",
            "holiday_id": "1",
            "holiday_ids": "1",
            "kloter_ids": "1",
            "status": "1",
            "komentar": "Komentar pengujian",
            "password": "test-password",
            "new_password": "test-password",
        }
        if csrf_token is not None:
            data["csrf_token"] = csrf_token
        if csrf_header is _DEFAULT_CSRF_HEADER:
            csrf_header = csrf_token
        headers = {}
        if csrf_header is not None:
            headers["X-CSRF-Token"] = csrf_header
        return self.client.request(
            method,
            self._concrete_path(path),
            data=data,
            headers=headers,
            follow_redirects=False,
        )

    def test_form_mutation_routes_reject_invalid_tokens_before_database_access(self):
        for path in sorted(self.CSRF_PROTECTED_POST_ROUTES):
            for submitted_token in (None, "wrong-token", "csrf-other-session"):
                with self.subTest(path=path, submitted_token=submitted_token):
                    self._db_mock.reset_mock()
                    response = self._request_as(
                        "admin", "POST", path, csrf_token=submitted_token
                    )
                    self.assertEqual(response.status_code, 403)
                    self._db_mock.assert_not_called()

    def test_legacy_session_without_csrf_claim_is_rejected_before_database_access(self):
        self._db_mock.reset_mock()
        response = self._request_as("admin-legacy", "POST", "/admin/portal-joki/catatan/add")
        self.assertEqual(response.status_code, 403)
        self._db_mock.assert_not_called()

    def test_header_mutation_routes_reject_missing_invalid_and_cross_session_tokens_before_database(self):
        for method, path in sorted(self.CSRF_HEADER_PROTECTED_METHODS):
            for submitted_token in (None, "wrong-token", "csrf-other-session"):
                with self.subTest(method=method, path=path, token=submitted_token):
                    self._db_mock.reset_mock()
                    response = self._request_as(
                        "admin",
                        method,
                        path,
                        csrf_token=None,
                        csrf_header=submitted_token,
                    )
                    self.assertEqual(response.status_code, 403)
                    self.assertEqual(response.json(), {"detail": "CSRF validation failed."})
                    for token_value in ("csrf-admin-test", "csrf-other-session", "wrong-token"):
                        self.assertNotIn(token_value, response.text)
                    self._db_mock.assert_not_called()

    def test_header_mutation_routes_reject_body_token_when_header_is_invalid(self):
        method, path = "POST", "/admin/portal-joki/holiday/create"
        self._db_mock.reset_mock()
        response = self._request_as(
            "admin",
            method,
            path,
            csrf_token="csrf-admin-test",
            csrf_header="wrong-token",
        )
        self.assertEqual(response.status_code, 403)
        self._db_mock.assert_not_called()

    def test_header_mutation_routes_accept_the_current_session_token(self):
        for method, path in sorted(self.CSRF_HEADER_PROTECTED_METHODS):
            with self.subTest(method=method, path=path):
                response = self._request_as(
                    "admin",
                    method,
                    path,
                    csrf_token=None,
                    csrf_header="csrf-admin-test",
                )
                self.assertNotEqual(response.status_code, 403)

    def test_header_mutation_routes_keep_authentication_and_admin_role_gates(self):
        for method, path in sorted(self.CSRF_HEADER_PROTECTED_METHODS):
            with self.subTest(role="anonymous", method=method, path=path):
                response = self._request_as(
                    None, method, path, csrf_header=None
                )
                self.assertEqual(response.status_code, 303)
                self.assertEqual(response.headers.get("location"), "/login")
            with self.subTest(role="joki", method=method, path=path):
                response = self._request_as("joki", method, path)
                self.assertEqual(response.status_code, 403)

    def test_ajax_get_routes_do_not_require_a_csrf_header(self):
        for path in (
            "/admin/portal-joki/holiday/detail?holiday_id=1",
            "/admin/portal-joki/review/history/1",
        ):
            with self.subTest(path=path):
                self.client.cookies.set(settings.AUTH_COOKIE_NAME, "admin-test-session")
                response = self.client.get(path, follow_redirects=False)
                self.assertNotEqual(response.status_code, 403)

    def test_valid_session_token_passes_csrf_preflight_before_business_database_work(self):
        self._db_mock.reset_mock()
        response = self._request_as("admin", "POST", "/admin/portal-joki/catatan/add")
        self.assertNotEqual(response.status_code, 403)
        self._db_mock.assert_called()

    def test_valid_session_token_passes_preflight_on_every_protected_form_route(self):
        for path in sorted(self.CSRF_PROTECTED_POST_ROUTES):
            with self.subTest(path=path):
                response = self._request_as("admin", "POST", path)
                self.assertNotEqual(response.status_code, 403)

    def test_read_only_admin_get_routes_do_not_require_csrf_tokens(self):
        for path in (
            "/admin/portal-joki/catatan/",
            "/admin/portal-joki/kloter/",
            "/admin/portal-joki/joki/",
            "/admin/portal-joki/penugasan/",
        ):
            with self.subTest(path=path):
                response = self._request_as(
                    "admin", "GET", path, csrf_token=None
                )
                self.assertNotEqual(response.status_code, 403)

    def test_csrf_protected_route_manifest_matches_active_post_routes(self):
        active_post_routes = {
            path
            for method, path in self._admin_route_methods()
            if method == "POST" and path in self.CSRF_PROTECTED_POST_ROUTES
        }
        self.assertEqual(active_post_routes, self.CSRF_PROTECTED_POST_ROUTES)

    def test_every_active_admin_mutation_method_is_classified(self):
        expected = {
            ("POST", path)
            for path in (
                self.CSRF_PROTECTED_POST_ROUTES
                | self.EXPECTED_UNENFORCED_POST_ROUTES
            )
        } | self.EXPECTED_UNENFORCED_NON_POST_METHODS | self.CSRF_HEADER_PROTECTED_METHODS
        active = {
            (method, path)
            for method, path in self._admin_route_methods()
            if method in {"POST", "PUT", "PATCH", "DELETE"}
        }
        self.assertEqual(active, expected)

    def test_route_graph_reconciles_declarations_paths_and_methods(self):
        declarations = self._all_admin_route_objects()
        self.assertEqual(len(declarations), 80)
        self.assertEqual(len({getattr(route, "path", "") for route in declarations}), 76)
        self.assertEqual(len(self._admin_route_methods()), 82)
        self.assertEqual(len(self._affected_admin_route_methods()), 23)

    def test_every_affected_endpoint_rejects_requests_without_a_session(self):
        for method, path in self._affected_admin_route_methods():
            with self.subTest(method=method, path=path):
                response = self._request_as(None, method, path)
                self.assertEqual(response.status_code, 303)
                self.assertEqual(response.headers.get("location"), "/login")

    def test_every_affected_endpoint_rejects_a_joki_session_with_403(self):
        for method, path in self._affected_admin_route_methods():
            with self.subTest(method=method, path=path):
                response = self._request_as("joki", method, path)
                self.assertEqual(response.status_code, 403)

    def test_admin_session_passes_the_role_gate_on_every_affected_endpoint(self):
        for method, path in self._affected_admin_route_methods():
            with self.subTest(method=method, path=path):
                response = self._request_as("admin", method, path)
                self.assertNotIn(response.status_code, {401, 403})
                if response.status_code == 303:
                    self.assertNotEqual(response.headers.get("location"), "/login")

    def test_joki_dashboard_route_remains_accessible_to_joki(self):
        result = SimpleNamespace(
            summary={},
            today=[],
            calendar={},
            recent_uploads=[],
            progress={},
        )
        with patch(
            "app.portal_joki.joki.dashboard.DashboardService.execute",
            return_value=result,
        ):
            self.client.cookies.set(
                settings.AUTH_COOKIE_NAME,
                "joki-test-session",
            )
            response = self.client.get(
                "/joki/dashboard/data",
                follow_redirects=False,
            )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])


if __name__ == "__main__":
    unittest.main()
