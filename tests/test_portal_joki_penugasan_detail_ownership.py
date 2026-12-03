import logging
import unittest
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

from app.portal_joki.admin.penugasan import router as admin_penugasan_router
from app.portal_joki.joki import router as joki_router
from app.portal_joki.repositories.penugasan.penugasan_repo import (
    PenugasanRepository,
)
from app.portal_joki.repositories.review.review_repo import ReviewRepository
from app.portal_joki.repositories.upload.upload_repo import UploadRepository
from app.portal_joki.repositories.penugasan.progress_repo import ProgressRepository
from app.portal_joki.services.penugasan.detail import DetailService


class PortalJokiPenugasanOwnershipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._previous_disable = logging.root.manager.disable
        logging.disable(logging.CRITICAL)

    @classmethod
    def tearDownClass(cls):
        logging.disable(cls._previous_disable)

    def setUp(self):
        self.app = FastAPI()

        @self.app.middleware("http")
        async def inject_test_identity(request: Request, call_next):
            role = request.headers.get("x-test-role", "joki")
            joki_id = int(request.headers.get("x-test-joki-id", "7"))
            request.state.user = {
                "role": role,
                "id": joki_id,
                "joki_id": joki_id,
                "username": f"test-{role}",
                "kode": f"JOKI-{joki_id}",
                "nama": f"Joki {joki_id}",
            }
            return await call_next(request)

        self.app.include_router(joki_router)
        self.app.include_router(
            admin_penugasan_router,
            prefix="/admin/portal-joki",
        )
        self.client = TestClient(self.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

    @staticmethod
    def _task(task_id=41, joki_id=7):
        return {
            "id": task_id,
            "joki_id": joki_id,
            "status": 1,
            "created_at": None,
            "deadline": None,
        }

    def _patch_related(self, events=None):
        events = events if events is not None else []

        def mark(name, value):
            def call(*args, **kwargs):
                events.append(name)
                return value
            return call

        patches = [
            patch.object(UploadRepository, "get_by_penugasan", side_effect=mark("uploads", [])),
            patch.object(UploadRepository, "get_latest_by_penugasan", side_effect=mark("latest_upload", None)),
            patch.object(ReviewRepository, "get_history", side_effect=mark("reviews", [])),
            patch.object(ReviewRepository, "get_latest_review", side_effect=mark("latest_review", None)),
            patch.object(ProgressRepository, "get_progress_stats", side_effect=mark("progress", {})),
        ]
        return patches

    def test_joki_a_cannot_read_another_jokis_detail_or_related_history(self):
        patches = [
            patch.object(PenugasanRepository, "exists_for_joki", create=True, return_value=False),
            patch.object(PenugasanRepository, "get", return_value=self._task(41, 22)),
            *self._patch_related(),
            patch("app.portal_joki.joki.penugasan.templates.TemplateResponse", return_value=JSONResponse({"ok": True})),
        ]
        with patches[0] as ownership_check, patches[1] as detail_query:
            with patches[2] as uploads, patches[3] as latest_upload:
                with patches[4] as reviews, patches[5] as latest_review:
                    with patches[6] as progress, patches[7]:
                        response = self.client.get("/joki/penugasan/41")

        self.assertEqual(response.status_code, 404)
        ownership_check.assert_called_once_with(41, 7)
        detail_query.assert_not_called()
        uploads.assert_not_called()
        latest_upload.assert_not_called()
        reviews.assert_not_called()
        latest_review.assert_not_called()
        progress.assert_not_called()

    def test_joki_a_can_read_own_detail_and_its_related_data(self):
        events = []
        ownership = patch.object(
            PenugasanRepository,
            "exists_for_joki",
            create=True,
            side_effect=lambda task_id, joki_id: events.append(("owner", task_id, joki_id)) or True,
        )
        detail = patch.object(
            PenugasanRepository,
            "get",
            side_effect=lambda task_id, **kwargs: events.append(("detail", task_id, kwargs.get("joki_id"))) or self._task(task_id, 7),
        )
        related = self._patch_related(events)
        template = patch(
            "app.portal_joki.joki.penugasan.templates.TemplateResponse",
            return_value=JSONResponse({"success": True}),
        )
        with ownership as ownership_check, detail as detail_query:
            with related[0], related[1], related[2], related[3], related[4], template:
                response = self.client.get("/joki/penugasan/41", headers={"x-test-joki-id": "7"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(events[0], ("owner", 41, 7))
        self.assertEqual(events[1], ("detail", 41, 7))
        ownership_check.assert_called_once_with(41, 7)
        detail_query.assert_called_once_with(41, joki_id=7)
        self.assertIn("uploads", events)
        self.assertIn("reviews", events)

    def test_joki_b_can_read_own_detail(self):
        with patch.object(PenugasanRepository, "exists_for_joki", create=True, return_value=True) as ownership_check:
            with patch.object(PenugasanRepository, "get", return_value=self._task(42, 22)) as detail_query:
                related = self._patch_related()
                with related[0], related[1], related[2], related[3], related[4]:
                    with patch(
                        "app.portal_joki.joki.penugasan.templates.TemplateResponse",
                        return_value=JSONResponse({"success": True}),
                    ):
                        response = self.client.get(
                            "/joki/penugasan/42",
                            headers={"x-test-joki-id": "22"},
                        )

        self.assertEqual(response.status_code, 200)
        ownership_check.assert_called_once_with(42, 22)
        detail_query.assert_called_once_with(42, joki_id=22)

    def test_missing_assignment_returns_not_found_without_related_reads(self):
        with patch.object(PenugasanRepository, "exists_for_joki", create=True, return_value=True):
            with patch.object(PenugasanRepository, "get", return_value=None) as detail_query:
                related = self._patch_related()
                with related[0] as uploads, related[2] as reviews:
                    response = self.client.get("/joki/penugasan/999")

        self.assertEqual(response.status_code, 404)
        detail_query.assert_called_once_with(999, joki_id=7)
        uploads.assert_not_called()
        reviews.assert_not_called()

    def test_history_service_rejects_non_owner_before_loading_upload_or_review_history(self):
        with patch.object(PenugasanRepository, "exists_for_joki", create=True, return_value=False) as ownership_check:
            with patch.object(PenugasanRepository, "get_with_upload_history", create=True) as history_query:
                result = DetailService.execute_with_upload_history(41, joki_id=7)

        self.assertFalse(result["success"])
        self.assertEqual(result["message"], "Penugasan tidak ditemukan.")
        ownership_check.assert_called_once_with(41, 7)
        history_query.assert_not_called()

    def test_service_loads_upload_and_review_histories_only_after_owner_check(self):
        events = []
        owner_check = patch.object(
            PenugasanRepository,
            "exists_for_joki",
            create=True,
            side_effect=lambda task_id, joki_id: events.append("owner_check") or True,
        )
        detail_query = patch.object(
            PenugasanRepository,
            "get",
            side_effect=lambda task_id, **kwargs: events.append("detail_query") or self._task(task_id, kwargs.get("joki_id")),
        )
        related = self._patch_related(events)
        with owner_check, detail_query:
            with related[0], related[1], related[2], related[3], related[4]:
                result = DetailService.execute(
                    41,
                    include_related=True,
                    include_history=True,
                    joki_id=7,
                )

        self.assertTrue(result.success)
        self.assertEqual(events[:2], ["owner_check", "detail_query"])
        self.assertLess(events.index("owner_check"), events.index("uploads"))
        self.assertLess(events.index("owner_check"), events.index("reviews"))

    def test_admin_service_access_remains_unscoped(self):
        with patch.object(PenugasanRepository, "exists_for_joki", create=True) as ownership_check:
            with patch.object(PenugasanRepository, "get", return_value=self._task(41, 7)) as detail_query:
                result = DetailService.execute(41, include_related=False)

        self.assertTrue(result.success)
        ownership_check.assert_not_called()
        detail_query.assert_called_once_with(41)

    def test_admin_detail_route_remains_available_without_joki_owner_filter(self):
        result = SimpleNamespace(
            success=True,
            data=self._task(41, 7),
            related={"uploads": [], "reviews": []},
            message="OK",
        )
        with patch(
            "app.portal_joki.admin.penugasan.page.DetailService.execute",
            return_value=result,
        ) as detail_service:
            with patch(
                "app.portal_joki.admin.penugasan.page.templates.TemplateResponse",
                return_value=JSONResponse({"success": True}),
            ):
                response = self.client.get(
                    "/admin/portal-joki/penugasan/41",
                    headers={"x-test-role": "admin"},
                )

        self.assertEqual(response.status_code, 200)
        detail_service.assert_called_once_with(
            penugasan_id=41,
            include_related=True,
        )

    def test_repository_ownership_check_uses_both_ids(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = (1,)
        cursor_context = MagicMock()
        cursor_context.__enter__.return_value = cursor

        with patch(
            "app.portal_joki.repositories.penugasan.penugasan_repo.get_clean_dict_cursor",
            return_value=cursor_context,
        ):
            self.assertTrue(PenugasanRepository.exists_for_joki(41, 7))

        query, params = cursor.execute.call_args.args
        normalized_query = " ".join(query.split())
        self.assertIn("WHERE id = %s AND joki_id = %s", normalized_query)
        self.assertEqual(params, (41, 7))

    def test_repository_upload_review_history_query_is_owner_scoped(self):
        cursor = MagicMock()
        cursor.fetchone.return_value = self._task(41, 7)
        cursor_context = MagicMock()
        cursor_context.__enter__.return_value = cursor

        with patch(
            "app.portal_joki.repositories.penugasan.penugasan_repo.get_clean_dict_cursor",
            return_value=cursor_context,
        ):
            PenugasanRepository.get_with_upload_history(41, joki_id=7)

        query, params = cursor.execute.call_args.args
        normalized_query = " ".join(query.split())
        self.assertIn("WHERE p.id = %s AND p.joki_id = %s", normalized_query)
        self.assertEqual(params, (41, 7))

    def test_repository_detail_query_filters_by_both_ids(self):
        class FakeCursor:
            def __init__(self):
                self.query = ""
                self.params = None

            def execute(self, query, params):
                self.query = query
                self.params = params

            def fetchone(self):
                return self._row

        cursor = FakeCursor()
        cursor._row = self._task(41, 7)

        @contextmanager
        def fake_cursor(*args, **kwargs):
            yield cursor

        with patch(
            "app.portal_joki.repositories.penugasan.penugasan_repo.get_clean_dict_cursor",
            fake_cursor,
        ):
            PenugasanRepository.get(41, joki_id=7)

        normalized_query = " ".join(cursor.query.split())
        self.assertIn("WHERE p.id = %s AND p.joki_id = %s", normalized_query)
        self.assertEqual(cursor.params, (41, 7))


if __name__ == "__main__":
    unittest.main()
