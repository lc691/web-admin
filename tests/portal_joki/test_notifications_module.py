import asyncio
import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import Request

from app.portal_joki.modules.notifications.service import (
    NotificationFeatureService,
    NotificationService,
)


class NotificationFeatureServiceTests(unittest.TestCase):
    def test_revision_event_uses_supported_event_type_and_review_key(self):
        with patch(
            "app.portal_joki.modules.notifications.service.NotificationRepository.create_once",
            return_value=None,
        ) as create:
            NotificationFeatureService.notify_revision(
                assignment_id=41,
                review_id=12,
                joki_id=7,
                komentar="Tolong lengkapi bagian metode.",
            )

        create.assert_called_once()
        payload = create.call_args.kwargs
        self.assertEqual(payload["recipient_type"], "joki")
        self.assertEqual(payload["event_type"], "task_revision")
        self.assertEqual(payload["event_key"], "review:12:revision")
        self.assertEqual(payload["assignment_id"], 41)
        self.assertIn("Tolong lengkapi bagian metode.", payload["message"])

    def test_long_comment_is_limited_to_database_message_size(self):
        with patch(
            "app.portal_joki.modules.notifications.service.NotificationRepository.create_once",
            return_value=None,
        ) as create:
            NotificationFeatureService.notify_revision(
                assignment_id=41,
                review_id=12,
                joki_id=7,
                komentar="x" * 1000,
            )
        self.assertEqual(len(create.call_args.kwargs["message"]), 500)

    def test_upload_notification_reports_delivery_failure(self):
        with (
            patch(
                "app.portal_joki.modules.notifications.service.NotificationRepository.list_admin_ids",
                return_value=[4],
            ),
            patch(
                "app.portal_joki.modules.notifications.service.NotificationRepository.create_once",
                side_effect=RuntimeError("database unavailable"),
            ),
        ):
            delivered = NotificationFeatureService.notify_upload(
                assignment_id=41,
                upload_id=88,
                joki_name="Joki",
            )
        self.assertFalse(delivered)

    def test_mark_read_keeps_recipient_scope(self):
        with patch(
            "app.portal_joki.modules.notifications.service.NotificationRepository.mark_read",
            return_value=True,
        ) as mark_read:
            self.assertTrue(NotificationFeatureService.mark_read(3, "joki", 7))
        mark_read.assert_called_once_with(3, "joki", 7)

    def test_invalid_recipient_cannot_mark_notification_read(self):
        with patch(
            "app.portal_joki.modules.notifications.service.NotificationRepository.mark_read"
        ) as mark_read:
            self.assertFalse(NotificationFeatureService.mark_read(3, "admin", 0))
            self.assertFalse(NotificationFeatureService.mark_read(3, "unknown", 7))
        mark_read.assert_not_called()

    def test_status_transition_notifies_only_after_success(self):
        result = SimpleNamespace(
            success=True,
            old_status=1,
            status=2,
            data={"joki_id": 7},
        )
        with patch.object(NotificationService, "notify_status_revision") as notify:
            NotificationFeatureService.notify_status_transition(41, result)
        notify.assert_called_once()
        self.assertEqual(notify.call_args.kwargs["assignment_id"], 41)
        self.assertEqual(notify.call_args.kwargs["joki_id"], 7)
        self.assertTrue(notify.call_args.kwargs["transition_id"])



class NotificationRouteHandlerTests(unittest.TestCase):
    def test_admin_inbox_uses_authenticated_admin_id(self):
        from app.portal_joki.presentation.admin.notifications.routes import notifications_list

        request = Mock(spec=Request)
        with (
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.require_admin",
                return_value={"id": 19},
            ),
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.NotificationService.inbox",
                return_value={"notifications": [], "unread_count": 0},
            ) as inbox,
        ):
            response = asyncio.run(notifications_list(request))

        inbox.assert_called_once_with("admin", 19)
        self.assertEqual(json.loads(response.body)["success"], True)

    def test_admin_mark_read_uses_authenticated_owner_and_csrf(self):
        from app.portal_joki.presentation.admin.notifications.routes import notifications_mark_read

        request = Mock(spec=Request)
        request.headers = {"X-CSRF-Token": "token"}
        with (
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.require_admin",
                return_value={"user_id": 23},
            ),
            patch("app.portal_joki.presentation.admin.notifications.routes.require_csrf_token"),
            patch(
                "app.portal_joki.presentation.admin.notifications.routes.NotificationService.mark_read",
                return_value=True,
            ) as mark_read,
        ):
            response = asyncio.run(notifications_mark_read(5, request))

        mark_read.assert_called_once_with(5, "admin", 23)
        self.assertEqual(response, {"success": True})

    def test_joki_inbox_uses_authenticated_joki_id(self):
        from app.portal_joki.presentation.joki.notifications.routes import notifications_list

        with patch(
            "app.portal_joki.presentation.joki.notifications.routes.NotificationService.inbox",
            return_value={"notifications": [], "unread_count": 0},
        ) as inbox:
            response = asyncio.run(notifications_list(user={"id": 31}))

        inbox.assert_called_once_with("joki", 31)
        self.assertEqual(json.loads(response.body)["success"], True)

    def test_joki_mark_read_uses_authenticated_owner_and_csrf(self):
        from app.portal_joki.presentation.joki.notifications.routes import notifications_mark_read

        request = Mock(spec=Request)
        request.headers = {"X-CSRF-Token": "token"}
        with (
            patch("app.portal_joki.presentation.joki.notifications.routes.require_csrf_token"),
            patch(
                "app.portal_joki.presentation.joki.notifications.routes.NotificationService.mark_read",
                return_value=True,
            ) as mark_read,
        ):
            response = asyncio.run(
                notifications_mark_read(8, request, user={"id": 31})
            )

        mark_read.assert_called_once_with(8, "joki", 31)
        self.assertEqual(response, {"success": True})


class NotificationRouteRegistrationTests(unittest.TestCase):
    def test_web_and_android_notification_routes_are_registered(self):
        from app.main import app

        paths = app.openapi()["paths"]
        expected = {
            "/admin/portal-joki/notifications": {"get"},
            "/admin/portal-joki/notifications/{notification_id}/read": {"post"},
            "/portal-joki/notifications": {"get"},
            "/portal-joki/notifications/{notification_id}/read": {"post"},
            "/api/portal-joki/admin/notifications": {"get"},
            "/api/portal-joki/admin/notifications/{notification_id}/read": {"post"},
            "/api/portal-joki/notifications": {"get"},
            "/api/portal-joki/notifications/{notification_id}/read": {"post"},
        }
        for path, methods in expected.items():
            self.assertIn(path, paths, path)
            self.assertTrue(methods.issubset(paths[path]), path)


if __name__ == "__main__":
    unittest.main()
