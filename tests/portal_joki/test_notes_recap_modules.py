import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.portal_joki.modules.notes.service import CatatanNotFound, CatatanService
from app.portal_joki.modules.recaps.service import RekapService


class CatatanServiceTests(unittest.TestCase):
    def test_create_trims_note_before_repository_write(self):
        with patch(
            "app.portal_joki.modules.notes.service.CatatanRepository.create_from_assignment",
            return_value=17,
        ) as create:
            result = CatatanService.create_from_assignment(8, "  Catatan selesai  ")
        self.assertEqual(result, 17)
        create.assert_called_once_with(8, "Catatan selesai")

    def test_daily_page_builds_summary_and_assignment_statistics(self):
        records = {"items": [{"id": 1}], "total": 2, "page": 1, "per_page": 20, "total_pages": 1}
        with (
            patch.object(CatatanService, "list_by_date", return_value=records),
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.get_available_assignments",
                return_value=[{"id": 3}, {"id": 4}, {"id": 5}],
            ),
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.get_summary_by_date",
                return_value={"total": 900},
            ),
            patch("app.portal_joki.modules.notes.service.JokiRepository.get_active", return_value=["joki"]),
            patch("app.portal_joki.modules.notes.service.KloterRepository.get_active", return_value=["kloter"]),
        ):
            result = CatatanService.get_daily_page(tanggal="2026-12-17", page=1)
        self.assertEqual(result["summary"], {"total": 900})
        self.assertEqual(result["assignment_stats"], {
            "total_penugasan": 5,
            "belum_dicatat": 3,
            "sudah_dicatat": 2,
        })
        self.assertEqual(result["joki"], ["joki"])
        self.assertEqual(result["kloter"], ["kloter"])

    def test_delete_reports_missing_catatan_without_deleting(self):
        with (
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.get_by_id",
                return_value=None,
            ),
            patch("app.portal_joki.modules.notes.service.CatatanRepository.delete") as delete,
        ):
            with self.assertRaises(CatatanNotFound):
                CatatanService.delete(999)
        delete.assert_not_called()

    def test_bulk_delete_deduplicates_and_returns_first_date(self):
        with (
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.get_by_id",
                return_value={"tanggal": "2026-12-17"},
            ),
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.bulk_delete",
                return_value=2,
            ) as delete,
        ):
            result = CatatanService.bulk_delete(["4", 4, "9"])
        delete.assert_called_once_with([4, 9])
        self.assertEqual(result, {
            "deleted": 2,
            "requested": 2,
            "tanggal": "2026-12-17",
        })

    def test_web_and_android_create_adapters_share_service(self):
        from app.portal_joki.presentation.admin.notes.android_api import (
            CreateCatatanRequest,
            create_catatan,
        )
        from app.portal_joki.presentation.admin.notes.create import add

        request = SimpleNamespace(
            state=SimpleNamespace(user={"role": "admin", "_csrf_token": "expected"}),
            headers={"X-CSRF-Token": "expected"},
        )
        with (
            patch("app.portal_joki.presentation.admin.notes.create.require_csrf_token"),
            patch("app.portal_joki.presentation.admin.notes.android_api._mutation_access"),
            patch(
                "app.portal_joki.modules.notes.service.CatatanRepository.create_from_assignment",
                return_value=23,
            ) as create,
        ):
            web_response = add(
                request=request,
                penugasan_id=6,
                keterangan="  selesai  ",
                csrf_token="expected",
            )
            api_response = asyncio.run(
                create_catatan(
                    request=request,
                    payload=CreateCatatanRequest(penugasan_id=6, keterangan=" selesai "),
                )
            )
        self.assertEqual(web_response.status_code, 303)
        self.assertEqual(api_response.status_code, 201)
        self.assertEqual(create.call_count, 2)
        self.assertEqual(create.call_args_list[0].args, (6, "selesai"))
        self.assertEqual(create.call_args_list[1].args, (6, "selesai"))


class RekapServiceTests(unittest.TestCase):
    def test_daily_recap_combines_selected_group_with_summary(self):
        with (
            patch(
                "app.portal_joki.modules.recaps.service.RekapRepository.get_rekap_kloter",
                return_value=[{"nama_kloter": "Pagi"}],
            ),
            patch(
                "app.portal_joki.modules.recaps.service.RekapRepository.get_total_harian",
                return_value={"jumlah": 5},
            ),
        ):
            result = RekapService.get_daily_recap("2026-12-17", "kloter")
        self.assertEqual(result, {
            "tanggal": "2026-12-17",
            "kelompok": "kloter",
            "summary": {"jumlah": 5},
            "data": [{"nama_kloter": "Pagi"}],
        })

    def test_invalid_recap_group_is_rejected(self):
        with self.assertRaises(ValueError):
            RekapService.get_daily_recap("2026-12-17", "lainnya")

    def test_legacy_catatan_and_recap_routes_remain_registered(self):
        from app.main import app

        expected = {
            ("/admin/portal-joki/catatan/", "GET"),
            ("/admin/portal-joki/catatan/add", "POST"),
            ("/admin/portal-joki/catatan/delete/{catatan_id}", "POST"),
            ("/admin/portal-joki/catatan/bulk-delete", "POST"),
            ("/admin/portal-joki/catatan/export", "GET"),
            ("/admin/portal-joki/catatan/api", "GET"),
            ("/admin/portal-joki/rekap/", "GET"),
            ("/admin/portal-joki/rekap/joki", "GET"),
            ("/admin/portal-joki/rekap/kloter", "GET"),
            ("/api/portal-joki/admin/catatan", "GET"),
            ("/api/portal-joki/admin/catatan", "POST"),
            ("/api/portal-joki/admin/rekap", "GET"),
            ("/api/portal-joki/admin/rekap/joki", "GET"),
            ("/api/portal-joki/admin/rekap/kloter", "GET"),
        }
        routes = [
            (route.path, method)
            for route in app.routes
            for method in (getattr(route, "methods", None) or set())
        ]
        for route in expected:
            with self.subTest(route=route):
                self.assertIn(route, routes)


if __name__ == "__main__":
    unittest.main()
