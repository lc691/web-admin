import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.portal_joki.modules.master_kloter.service import KloterError, KloterService


class KloterServiceTests(unittest.TestCase):
    def test_create_normalizes_data_before_repository_write(self):
        item = {"id": 12, "kode": "K1", "nama": "Batch Satu"}
        with (
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.exists_kode",
                return_value=False,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.exists_nama",
                return_value=False,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.create",
                return_value=12,
            ) as create,
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.get_by_id",
                return_value=item,
            ),
        ):
            result = KloterService.create(
                kode=" K1 ",
                nama=" Batch Satu ",
                keterangan=" Keterangan ",
            )

        self.assertEqual(result, item)
        create.assert_called_once_with(
            kode="K1",
            nama="Batch Satu",
            keterangan="Keterangan",
            urutan=0,
            aktif=True,
        )

    def test_duplicate_code_stops_create(self):
        with (
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.exists_kode",
                return_value=True,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.create"
            ) as create,
        ):
            with self.assertRaises(KloterError) as raised:
                KloterService.create(kode="K1", nama="Batch Satu")

        self.assertEqual(raised.exception.code, "conflict")
        create.assert_not_called()

    def test_update_checks_unique_fields_and_persists_same_values(self):
        current = {"id": 4, "kode": "K4", "nama": "Lama", "aktif": True}
        updated = {"id": 4, "kode": "K4B", "nama": "Baru", "aktif": False}
        with (
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.get_by_id",
                side_effect=[current, updated],
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.exists_kode",
                return_value=False,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.exists_nama",
                return_value=False,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.update"
            ) as update,
        ):
            result = KloterService.update(
                4,
                kode=" K4B ",
                nama=" Baru ",
                keterangan=" ",
                urutan=3,
                aktif=False,
            )

        self.assertEqual(result, updated)
        update.assert_called_once_with(
            kloter_id=4,
            kode="K4B",
            nama="Baru",
            keterangan="",
            urutan=3,
            aktif=False,
        )

    def test_status_is_idempotent_and_sets_requested_state(self):
        current = {"id": 2, "kode": "K2", "aktif": True}
        with (
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.get_by_id",
                return_value=current,
            ),
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.bulk_update_status"
            ) as update_status,
        ):
            result = KloterService.set_status(2, True)

        self.assertEqual(result, current)
        update_status.assert_not_called()

    def test_bulk_delete_deduplicates_ids_and_reports_missing_rows(self):
        first_item = {"id": 1}
        with (
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.get_by_id",
                side_effect=[first_item, None],
            ) as get_by_id,
            patch(
                "app.portal_joki.modules.master_kloter.service.KloterRepository.delete"
            ) as delete,
        ):
            result = KloterService.bulk_delete([1, 2, 2])

        self.assertEqual(
            result,
            {
                "deleted": 1,
                "failed": [{"id": 2, "reason": "not_found"}],
            },
        )
        self.assertEqual(get_by_id.call_count, 2)
        delete.assert_called_once_with(1)

    def test_bulk_status_deduplicates_ids(self):
        with patch(
            "app.portal_joki.modules.master_kloter.service.KloterRepository.bulk_update_status",
            return_value=2,
        ) as update_status:
            updated = KloterService.bulk_update_status([1, 2, 2], False)

        self.assertEqual(updated, 2)
        update_status.assert_called_once_with([1, 2], False)

    def test_web_and_api_create_adapters_call_same_service(self):
        from app.portal_joki.modules.master_kloter.schemas import CreateKloterRequest
        from app.portal_joki.presentation.admin.master_kloter.android_api import (
            create_kloter as api_create_kloter,
        )
        from app.portal_joki.presentation.admin.master_kloter.create import (
            add as web_create_kloter,
        )

        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"role": "admin", "_csrf_token": "csrf"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "csrf"},
        )
        expected = {"id": 9, "kode": "K9", "nama": "Batch Sembilan"}
        payload = CreateKloterRequest(kode="K9", nama="Batch Sembilan")
        with patch(
            "app.portal_joki.presentation.admin.master_kloter.android_api.KloterService.create",
            return_value=expected,
        ) as api_service:
            api_response = asyncio.run(api_create_kloter(request, payload))
        self.assertEqual(api_response.status_code, 201)
        api_service.assert_called_once_with(
            kode="K9",
            nama="Batch Sembilan",
            keterangan="",
            urutan=0,
            aktif=True,
        )

        with patch(
            "app.portal_joki.presentation.admin.master_kloter.create.KloterService.create",
            return_value=expected,
        ) as web_service:
            web_response = web_create_kloter(
                request=request,
                kode="K9",
                nama="Batch Sembilan",
                keterangan="",
                urutan=0,
                aktif=True,
                csrf_token="csrf",
            )
        self.assertEqual(web_response.status_code, 303)
        web_service.assert_called_once_with(
            kode="K9",
            nama="Batch Sembilan",
            keterangan="",
            urutan=0,
            aktif=True,
        )

    def test_legacy_master_kloter_routes_are_preserved(self):
        from app.main import app

        expected = (
            ("/admin/portal-joki/kloter/", "GET"),
            ("/admin/portal-joki/kloter/add", "GET"),
            ("/admin/portal-joki/kloter/add", "POST"),
            ("/admin/portal-joki/kloter/edit/{kloter_id}", "GET"),
            ("/admin/portal-joki/kloter/edit/{kloter_id}", "POST"),
            ("/admin/portal-joki/kloter/toggle/{kloter_id}", "POST"),
            ("/admin/portal-joki/kloter/delete/{kloter_id}", "POST"),
            ("/admin/portal-joki/kloter/bulk-delete", "POST"),
            ("/admin/portal-joki/kloter/bulk-status", "POST"),
            ("/admin/portal-joki/kloter/api", "GET"),
            ("/admin/portal-joki/kloter/api/stats", "GET"),
            ("/admin/portal-joki/kloter/api/{kloter_id}", "GET"),
        )
        routes = [
            (route.path, getattr(route, "methods", None) or set())
            for route in app.routes
        ]
        for path, method in expected:
            with self.subTest(path=path, method=method):
                self.assertTrue(
                    any(route_path == path and method in methods for route_path, methods in routes)
                )


if __name__ == "__main__":
    unittest.main()
