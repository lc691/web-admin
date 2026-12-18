import asyncio
import json
import unittest
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import HTTPException, Request


class JokiFeatureAlignmentTests(unittest.TestCase):
    def test_android_dashboard_route_uses_shared_dashboard_service(self):
        from app.main import app
        from app.portal_joki.presentation.joki.dashboard.routes import android_dashboard_data

        self.assertTrue(any(
            route.path == "/api/portal-joki/dashboard/data"
            and "GET" in (getattr(route, "methods", None) or set())
            for route in app.routes
        ))
        result = SimpleNamespace(
            summary={"total": 3}, today=[], calendar=[],
            recent_uploads=[], progress={"persen": 50},
        )
        with patch(
            "app.portal_joki.presentation.joki.dashboard.routes.DashboardService.execute",
            return_value=result,
        ) as execute:
            response = asyncio.run(android_dashboard_data(user={"id": 8}))

        execute.assert_called_once_with(joki_id=8)
        body = json.loads(response.body)
        self.assertTrue(body["success"])
        self.assertEqual(body["data"]["summary"], {"total": 3})

    def test_joki_cannot_create_assignments_from_web_or_android_routes(self):
        from app.main import app

        routes = [
            (route.path, getattr(route, "methods", None) or set())
            for route in app.routes
        ]
        self.assertFalse(any(
            path == "/api/portal-joki/penugasan" and "POST" in methods
            for path, methods in routes
        ))
        self.assertFalse(any(
            path == "/portal-joki/penugasan/create" and "POST" in methods
            for path, methods in routes
        ))

    def test_static_assignment_data_route_precedes_dynamic_detail_route(self):
        from app.main import app

        paths = [getattr(route, "path", "") for route in app.routes]
        data_index = paths.index("/portal-joki/penugasan/data")
        detail_index = paths.index("/portal-joki/penugasan/{penugasan_id}")
        self.assertLess(data_index, detail_index)

    def test_legacy_assignment_create_handler_requires_admin(self):
        from app.portal_joki.presentation.joki.assignments.create import create_penugasan

        request = SimpleNamespace(state=SimpleNamespace(user={"role": "joki", "id": 8}))
        with (
            patch(
                "app.portal_joki.presentation.joki.assignments.create.require_admin",
                side_effect=HTTPException(status_code=403),
            ),
            patch(
                "app.portal_joki.presentation.joki.assignments.create.AssignmentService.create"
            ) as create,
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(create_penugasan(
                    request=request, tanggal="2026-12-17", joki_id=8,
                    kloter_id=2, absen_awal=1, absen_akhir=4,
                    target_judul=10, instruksi="Instruksi penugasan test",
                    deadline=None, csrf_token="token",
                ))
        self.assertEqual(raised.exception.status_code, 403)
        create.assert_not_called()

    def test_assignment_upload_rechecks_owner_inside_locked_transaction(self):
        from app.portal_joki.repositories.uploads.upload_repository import UploadRepository

        class Cursor:
            def __init__(self):
                self.statements = []

            def execute(self, statement, params=None):
                self.statements.append(statement)

            def fetchone(self):
                return {"id": 41, "status": 0, "joki_id": 9}

        cursor = Cursor()

        @contextmanager
        def fake_cursor_context(commit=False):
            yield cursor

        with patch(
            "app.portal_joki.repositories.uploads.upload_repository.get_clean_dict_cursor",
            side_effect=fake_cursor_context,
        ):
            result = UploadRepository.create_atomic(
                penugasan_id=41, file_path="/tmp/not-written.png",
                original_filename="hasil.png", mime_type="image/png",
                file_size=2048, expected_joki_id=8,
            )

        self.assertEqual(result, {"owner_mismatch": True})
        self.assertTrue(any("FOR UPDATE" in sql for sql in cursor.statements))
        self.assertFalse(any("INSERT INTO portal_joki_upload" in sql for sql in cursor.statements))

    def test_admin_login_accounts_have_collision_free_notification_ids(self):
        from app.portal_joki.modules.notifications.service import NotificationService

        self.assertEqual(
            NotificationService.admin_recipient_id({
                "user_id": 7, "auth_source": "portal_joki_admin_users",
            }),
            -7,
        )
        self.assertEqual(
            NotificationService.admin_recipient_id({
                "user_id": 7, "auth_source": "environment",
            }),
            7,
        )
        with patch(
            "app.portal_joki.modules.notifications.service.NotificationRepository.mark_read",
            return_value=True,
        ) as mark_read:
            self.assertTrue(NotificationService.mark_read(3, "admin", -7))
        mark_read.assert_called_once_with(3, "admin", -7)

    def test_upload_notifications_include_active_portal_admin_accounts(self):
        from app.portal_joki.repositories.notifications.notifications_repository import NotificationRepository

        class Cursor:
            def __init__(self):
                self.statement = ""

            def execute(self, statement, params=None):
                self.statement = statement

            def fetchall(self):
                return [{"recipient_id": 1}, {"recipient_id": -7}]

        cursor = Cursor()

        @contextmanager
        def fake_cursor_context():
            yield cursor, None

        with patch(
            "app.portal_joki.repositories.notifications.notifications_repository.get_dict_cursor_no_commit",
            side_effect=fake_cursor_context,
        ):
            recipients = NotificationRepository.list_admin_ids()

        self.assertEqual(recipients, [1, -7])
        self.assertIn("portal_joki_admin_users", cursor.statement)
        self.assertIn("is_active = TRUE", cursor.statement)

    def test_role_checks_keep_admin_and_joki_separate(self):
        from app.dependencies.auth import get_current_joki, require_admin

        request = SimpleNamespace(state=SimpleNamespace(user={"role": "joki"}))
        with self.assertRaises(HTTPException) as admin_error:
            require_admin(request)
        self.assertEqual(admin_error.exception.status_code, 403)

        with self.assertRaises(HTTPException) as joki_error:
            get_current_joki({"role": "admin", "user_id": 7})
        self.assertEqual(joki_error.exception.status_code, 403)

    def test_admin_notification_route_maps_database_admin_id(self):
        from app.portal_joki.presentation.admin.notifications.routes import notifications_list

        request = Mock(spec=Request)
        admin = {"user_id": 12, "auth_source": "portal_joki_admin_users"}
        with (
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.require_admin",
                return_value=admin,
            ),
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.NotificationService.inbox",
                return_value={"notifications": [], "unread_count": 0},
            ) as inbox,
        ):
            response = asyncio.run(notifications_list(request))

        inbox.assert_called_once_with("admin", -12)
        self.assertTrue(json.loads(response.body)["success"])


if __name__ == "__main__":
    unittest.main()
