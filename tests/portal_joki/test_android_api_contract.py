import asyncio
import unittest
from datetime import date
from unittest.mock import AsyncMock
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from app.portal_joki.presentation.admin.assignments.api import (
    CreatePenugasanRequest,
    create_penugasan_api,
)
from app.portal_joki.presentation.joki.assignments.queries import (
    penugasan_detail_data,
)
from app.portal_joki.presentation.joki.assignments.upload import (
    _process_upload,
    android_upload_penugasan_result,
)


class AndroidApiContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app.main import app

        cls.routes = [
            (route.path, getattr(route, "methods", None) or set())
            for route in app.routes
        ]

    def test_android_and_legacy_assignment_routes_are_registered(self):
        expected = (
            ("/api/portal-joki/admin/dashboard/data", "GET"),
            ("/api/portal-joki/admin/dashboard/refresh", "POST"),
            ("/api/portal-joki/admin/joki", "GET"),
            ("/api/portal-joki/admin/joki", "POST"),
            ("/api/portal-joki/admin/joki/{joki_id}", "GET"),
            ("/api/portal-joki/admin/joki/{joki_id}", "PATCH"),
            ("/api/portal-joki/admin/joki/{joki_id}/status", "PATCH"),
            ("/api/portal-joki/admin/joki/{joki_id}/reset-password", "POST"),
            ("/api/portal-joki/admin/kloter", "GET"),
            ("/api/portal-joki/admin/kloter", "POST"),
            ("/api/portal-joki/admin/kloter/{kloter_id}", "PUT"),
            ("/api/portal-joki/admin/kloter/{kloter_id}", "DELETE"),
            ("/api/portal-joki/admin/kloter/{kloter_id}/status", "PATCH"),
            ("/api/portal-joki/admin/kloter/bulk-status", "POST"),
            ("/api/portal-joki/admin/kloter/bulk-delete", "POST"),
            ("/api/portal-joki/admin/catatan", "GET"),
            ("/api/portal-joki/admin/catatan", "POST"),
            ("/api/portal-joki/admin/catatan/{catatan_id}", "DELETE"),
            ("/api/portal-joki/admin/catatan/bulk-delete", "POST"),
            ("/api/portal-joki/admin/catatan/export", "GET"),
            ("/api/portal-joki/admin/rekap", "GET"),
            ("/api/portal-joki/admin/rekap/joki", "GET"),
            ("/api/portal-joki/admin/rekap/kloter", "GET"),
            ("/api/portal-joki/admin/dashboard/data", "GET"),
            ("/api/portal-joki/admin/dashboard/summary", "GET"),
            ("/api/portal-joki/admin/dashboard/today", "GET"),
            ("/api/portal-joki/admin/dashboard/uploads", "GET"),
            ("/api/portal-joki/admin/dashboard/top-joki", "GET"),
            ("/api/portal-joki/admin/dashboard/latest-review", "GET"),
            ("/api/portal-joki/admin/dashboard/quick-stats", "GET"),
            ("/api/portal-joki/admin/dashboard/chart-data", "GET"),
            ("/api/portal-joki/admin/dashboard/refresh", "POST"),
            ("/api/auth/login", "POST"),
            ("/api/portal-joki/profile", "GET"),
            ("/api/portal-joki/profile", "PATCH"),
            ("/api/portal-joki/profile/password", "POST"),
            ("/api/portal-joki/penugasan", "GET"),
            ("/api/portal-joki/penugasan/{penugasan_id}", "GET"),
            ("/api/portal-joki/penugasan/{penugasan_id}/upload", "POST"),
            ("/api/portal-joki/penugasan/{penugasan_id}/upload/{upload_id}/file", "GET"),
            ("/portal-joki/penugasan/{penugasan_id}/upload", "POST"),
            ("/portal-joki/penugasan/{penugasan_id}/upload/{upload_id}/file", "GET"),
            ("/api/portal-joki/admin/penugasan", "GET"),
            ("/api/portal-joki/admin/penugasan", "POST"),
            ("/api/portal-joki/admin/penugasan/{penugasan_id}", "GET"),
            ("/api/portal-joki/admin/penugasan/{penugasan_id}", "PUT"),
            ("/api/portal-joki/admin/penugasan/{penugasan_id}/status", "PATCH"),
            ("/portal-joki/penugasan/data", "GET"),
            ("/portal-joki/penugasan/{penugasan_id}/data", "GET"),
            ("/admin/portal-joki/penugasan/api", "GET"),
            ("/admin/portal-joki/penugasan/api", "POST"),
            ("/admin/portal-joki/penugasan/api/{penugasan_id}", "GET"),
            ("/admin/portal-joki/penugasan/api/{penugasan_id}", "PUT"),
            ("/admin/portal-joki/penugasan/api/{penugasan_id}/status", "PATCH"),
        )
        for path, method in expected:
            with self.subTest(path=path, method=method):
                self.assertTrue(
                    any(
                        route_path == path and method in methods
                        for route_path, methods in self.routes
                    )
                )


    def test_android_admin_module_aliases_are_registered_and_protected(self):
        from app.dependencies.auth import require_admin
        from app.main import app

        expected = (
            ("/api/portal-joki/admin/dashboard/data", "GET"),
            ("/api/portal-joki/admin/dashboard/refresh", "POST"),
            ("/api/portal-joki/admin/joki", "GET"),
            ("/api/portal-joki/admin/joki", "POST"),
            ("/api/portal-joki/admin/joki/{joki_id}", "GET"),
            ("/api/portal-joki/admin/joki/{joki_id}", "PATCH"),
            ("/api/portal-joki/admin/joki/{joki_id}/status", "PATCH"),
            ("/api/portal-joki/admin/joki/{joki_id}/reset-password", "POST"),
            ("/api/portal-joki/admin/kloter", "POST"),
            ("/api/portal-joki/admin/kloter/{kloter_id}", "PUT"),
            ("/api/portal-joki/admin/kloter/{kloter_id}", "DELETE"),
            ("/api/portal-joki/admin/kloter/{kloter_id}/status", "PATCH"),
            ("/api/portal-joki/admin/kloter/bulk-status", "POST"),
            ("/api/portal-joki/admin/kloter/bulk-delete", "POST"),
            ("/api/portal-joki/admin/catatan", "POST"),
            ("/api/portal-joki/admin/catatan/{catatan_id}", "DELETE"),
            ("/api/portal-joki/admin/catatan/bulk-delete", "POST"),
            ("/api/portal-joki/admin/catatan/export", "GET"),
            ("/api/portal-joki/admin/rekap", "GET"),
            ("/api/portal-joki/admin/rekap/joki", "GET"),
            ("/api/portal-joki/admin/rekap/kloter", "GET"),
            ("/api/portal-joki/admin/kloter", "GET"),
            ("/api/portal-joki/admin/kloter/stats", "GET"),
            ("/api/portal-joki/admin/kloter/{kloter_id}", "GET"),
            ("/api/portal-joki/admin/catatan", "GET"),
            ("/api/portal-joki/admin/calendar/data", "GET"),
            ("/api/portal-joki/admin/calendar/day", "GET"),
            ("/api/portal-joki/admin/calendar/week", "GET"),
            ("/api/portal-joki/admin/calendar/stats", "GET"),
            ("/api/portal-joki/admin/calendar/holidays", "GET"),
            ("/api/portal-joki/admin/holiday/detail", "GET"),
            ("/api/portal-joki/admin/holiday/create", "POST"),
            ("/api/portal-joki/admin/holiday/update", "POST"),
            ("/api/portal-joki/admin/holiday/delete", "POST"),
            ("/api/portal-joki/admin/holiday/bulk-delete", "POST"),
            ("/api/portal-joki/admin/review/cycles/{penugasan_id}/{nomor}/revision", "POST"),
            ("/api/portal-joki/admin/review/cycles/{penugasan_id}/{nomor}/reject", "POST"),
            ("/api/portal-joki/admin/review/{review_id}/comment", "POST"),
            ("/api/portal-joki/admin/review/pending", "GET"),
            ("/api/portal-joki/admin/review/cycles/{penugasan_id}/{nomor}/approve", "POST"),
            ("/api/portal-joki/admin/laporan/statistik", "GET"),
            ("/api/portal-joki/admin/laporan/rentang", "GET"),
            ("/api/portal-joki/admin/notifications", "GET"),
            ("/api/portal-joki/admin/notifications/{notification_id}/read", "POST"),
        )
        route_by_key = {
            (route.path, method): route
            for route in app.routes
            for method in (getattr(route, "methods", None) or set())
        }
        for path, method in expected:
            with self.subTest(path=path, method=method):
                self.assertIn((path, method), route_by_key)
                route = route_by_key[(path, method)]
                self.assertTrue(
                    any(
                        dependency.call is require_admin
                        for dependency in route.dependant.dependencies
                    ),
                    "Android Admin route must require an Admin session",
                )

        legacy_paths = {
            route.path for route in app.routes
            if getattr(route, "path", "").startswith("/admin/portal-joki/")
        }
        self.assertIn("/admin/portal-joki/kloter/api", legacy_paths)
        self.assertIn("/admin/portal-joki/catatan/api", legacy_paths)
        self.assertIn("/admin/portal-joki/calendar/data", legacy_paths)

    def test_android_admin_json_mutations_enforce_csrf(self):
        from app.portal_joki.presentation.admin.master_joki.api_routes import (
            CreateJokiRequest,
            create_joki,
        )
        from app.portal_joki.presentation.admin.master_kloter.android_api import (
            CreateKloterRequest,
            create_kloter,
        )
        from app.portal_joki.presentation.admin.notes.android_api import (
            CreateCatatanRequest,
            create_catatan,
        )
        from app.portal_joki.presentation.admin.holidays.android_api import (
            HolidayWriteRequest,
            create_holiday,
        )
        from app.portal_joki.presentation.admin.reviews.android_api import (
            ReviewApproveRequest,
            approve_cycle,
        )

        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"role": "admin", "_csrf_token": "expected"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "wrong"},
        )
        cases = (
            (
                create_joki,
                {"request": request, "payload": CreateJokiRequest(
                    kode="JOKI01", nama="Joki Test", password="StrongPass1",
                )},
                "app.portal_joki.presentation.admin.master_joki.api_routes.MasterJokiService.create",
            ),
            (
                create_kloter,
                {"request": request, "payload": CreateKloterRequest(kode="K1", nama="Kloter 1")},
                "app.portal_joki.presentation.admin.master_kloter.android_api.KloterService.create",
            ),
            (
                create_catatan,
                {"request": request, "payload": CreateCatatanRequest(penugasan_id=1)},
                "app.portal_joki.presentation.admin.notes.android_api.CatatanService.create_from_assignment",
            ),
            (
                create_holiday,
                {"request": request, "payload": HolidayWriteRequest(tanggal="2026-12-25", nama="Libur")},
                "app.portal_joki.presentation.admin.holidays.android_api.HolidayService.create",
            ),
            (
                approve_cycle,
                {
                    "request": request,
                    "penugasan_id": 1,
                    "nomor": 1,
                    "payload": ReviewApproveRequest(),
                },
                "app.portal_joki.modules.reviews.service.create_review_and_update_status",
            ),
        )
        for endpoint, kwargs, target in cases:
            with self.subTest(endpoint=endpoint.__name__):
                with patch(target) as operation:
                    with self.assertRaises(HTTPException) as raised:
                        asyncio.run(endpoint(**kwargs))
                self.assertEqual(raised.exception.status_code, 403)
                operation.assert_not_called()

    def test_generated_joki_password_is_returned_once_and_blank_uses_generator(self):
        import json
        from app.portal_joki.presentation.admin.master_joki.api_routes import (
            ResetJokiPasswordRequest,
            reset_joki_password,
        )

        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"role": "admin", "_csrf_token": "expected"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "expected"},
        )
        result = {
            "success": True,
            "message": "Password berhasil direset.",
            "user": {"id": 8, "kode": "JOKI08", "nama": "Joki Delapan"},
            "generated": True,
            "new_password": "Generated8Pass",
        }
        with patch(
            "app.portal_joki.presentation.admin.master_joki.api_routes.MasterJokiService.reset_password",
            return_value=result,
        ) as reset:
            response = asyncio.run(
                reset_joki_password(
                    request=request,
                    joki_id=8,
                    payload=ResetJokiPasswordRequest(new_password="   "),
                )
            )

        reset.assert_called_once_with(8, None)
        body = json.loads(response.body)
        self.assertTrue(body["generated"])
        self.assertEqual(body["new_password"], "Generated8Pass")

    def test_android_recap_rejects_invalid_date_before_repository_access(self):
        from app.portal_joki.presentation.admin.recaps.api_routes import daily_recap

        request = SimpleNamespace(state=SimpleNamespace(user={"role": "admin"}))
        with patch(
            "app.portal_joki.presentation.admin.recaps.api_routes.RekapService.get_daily_recap"
        ) as get_recap:
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(daily_recap(request=request, tanggal="invalid"))
        self.assertEqual(raised.exception.status_code, 400)
        get_recap.assert_not_called()

    def test_admin_assignment_mutation_requires_valid_csrf(self):
        payload = CreatePenugasanRequest(
            tanggal=date(2026, 12, 20),
            joki_id=9,
            kloter_id=2,
            absen_awal=1,
            absen_akhir=4,
            target_judul=100,
            instruksi="Instruksi tugas yang cukup panjang",
        )
        request = SimpleNamespace(
            state=SimpleNamespace(
                user={
                    "role": "admin",
                    "username": "admin-test",
                    "_csrf_token": "expected",
                },
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "wrong"},
        )
        with patch(
            "app.portal_joki.presentation.admin.assignments.api.AssignmentService.create"
        ) as execute:
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(create_penugasan_api(request, payload))

        self.assertEqual(raised.exception.status_code, 403)
        execute.assert_not_called()

    def test_joki_detail_uses_authenticated_owner_id(self):
        result = SimpleNamespace(
            success=True,
            to_dict=lambda: {"success": True, "data": {"id": 42}},
        )
        with patch(
            "app.portal_joki.presentation.joki.assignments.queries.AssignmentService.detail",
            return_value=result,
        ) as execute:
            response = asyncio.run(
                penugasan_detail_data(
                    penugasan_id=42,
                    user={"id": 9, "role": "joki"},
                )
            )

        self.assertEqual(response.status_code, 200)
        execute.assert_called_once_with(penugasan_id=42, joki_id=9)

    def test_android_upload_returns_json_with_canonical_file_url(self):
        result = SimpleNamespace(
            upload_id=55,
            message="Upload berhasil.",
            warnings=["Catatan validasi"],
        )
        with patch(
            "app.portal_joki.presentation.joki.assignments.upload._process_upload",
            new=AsyncMock(return_value=result),
        ) as process:
            response = asyncio.run(
                android_upload_penugasan_result(
                    request=SimpleNamespace(),
                    penugasan_id=42,
                    file=SimpleNamespace(),
                    catatan="",
                    csrf_token="csrf",
                    joki_id=9,
                    user={"id": 9, "role": "joki"},
                )
            )

        self.assertEqual(response.status_code, 201)
        process.assert_awaited_once()
        body = __import__("json").loads(response.body)
        self.assertEqual(body["data"]["upload_id"], 55)
        self.assertEqual(
            body["data"]["file_url"],
            "/api/portal-joki/penugasan/42/upload/55/file",
        )

    def test_upload_rejects_invalid_csrf_before_owner_lookup(self):
        class DummyFile:
            closed = False

            async def close(self):
                self.closed = True

        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"_csrf_token": "expected"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "wrong"},
        )
        uploaded_file = DummyFile()
        with patch(
            "app.portal_joki.presentation.joki.assignments.upload.AssignmentService.detail"
        ) as detail:
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(
                    _process_upload(
                        request=request,
                        penugasan_id=42,
                        file=uploaded_file,
                        catatan="",
                        csrf_token="",
                        joki_id=9,
                        user={"id": 9, "nama": "Joki"},
                    )
                )

        self.assertEqual(raised.exception.status_code, 403)
        self.assertTrue(uploaded_file.closed)
        detail.assert_not_called()

    def test_joki_cannot_create_assignment_through_admin_api(self):
        payload = CreatePenugasanRequest(
            tanggal=date(2026, 12, 20),
            joki_id=9,
            kloter_id=2,
            absen_awal=1,
            absen_akhir=4,
            target_judul=100,
            instruksi="Instruksi tugas yang cukup panjang",
        )
        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"role": "joki", "username": "joki-test"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "token"},
        )
        with patch(
            "app.portal_joki.presentation.admin.assignments.api.AssignmentService.create"
        ) as execute:
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(create_penugasan_api(request, payload))

        self.assertEqual(raised.exception.status_code, 403)
        execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
