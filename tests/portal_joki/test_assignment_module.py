import asyncio
import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch

from app.portal_joki.modules.assignments.schemas import CreatePenugasanRequest
from app.portal_joki.modules.assignments.service import AssignmentService


class AssignmentServiceTests(unittest.TestCase):
    def test_create_uses_existing_validation_service_then_notifies_joki(self):
        result = SimpleNamespace(success=True, penugasan_id=71)
        values = {
            "tanggal": date(2026, 12, 17),
            "joki_id": 8,
            "kloter_id": 2,
            "absen_awal": 1,
            "absen_akhir": 4,
            "target_judul": 100,
            "instruksi": "Instruksi tugas yang cukup panjang",
            "deadline": date(2026, 12, 19),
            "created_by": "admin",
        }
        with (
            patch(
                "app.portal_joki.modules.assignments.service.CreateService.execute",
                return_value=result,
            ) as create,
            patch(
                "app.portal_joki.modules.assignments.service.NotificationService.notify_assignment"
            ) as notify,
        ):
            actual = AssignmentService.create(**values)
        self.assertIs(actual, result)
        create.assert_called_once_with(**values)
        notify.assert_called_once_with(71, 8)

    def test_failed_create_does_not_send_notification(self):
        result = SimpleNamespace(success=False, penugasan_id=None)
        with (
            patch(
                "app.portal_joki.modules.assignments.service.CreateService.execute",
                return_value=result,
            ),
            patch(
                "app.portal_joki.modules.assignments.service.NotificationService.notify_assignment"
            ) as notify,
        ):
            AssignmentService.create(joki_id=8)
        notify.assert_not_called()

    def test_status_update_and_transition_notification_share_service(self):
        result = SimpleNamespace(success=True, status=2)
        values = {"penugasan_id": 71, "status": 2, "updated_by": "admin", "force": True}
        with (
            patch(
                "app.portal_joki.modules.assignments.service.ProgressService.execute",
                return_value=result,
            ) as update,
            patch(
                "app.portal_joki.modules.assignments.service.notify_status_transition"
            ) as notify,
        ):
            actual = AssignmentService.update_status(**values)
        self.assertIs(actual, result)
        update.assert_called_once_with(**values)
        notify.assert_called_once_with(71, result)

    def test_next_absen_uses_active_joki_limit(self):
        expected = {"absen_awal": 5, "absen_akhir": 8}
        with (
            patch(
                "app.portal_joki.modules.assignments.service.AuthRepository.get_active",
                return_value=[{"id": 8, "max_absen": 8}],
            ),
            patch(
                "app.portal_joki.modules.assignments.service.PenugasanRepository.get_next_absen",
                return_value=expected,
            ) as get_next,
        ):
            result = AssignmentService.get_next_absen(date(2026, 12, 17), 8)
        self.assertEqual(result, expected)
        get_next.assert_called_once_with(date(2026, 12, 17), 8, 8)


class AssignmentAdapterTests(unittest.TestCase):
    def test_web_and_android_create_use_same_feature_service(self):
        from app.portal_joki.presentation.admin.assignments.api import create_penugasan_api
        from app.portal_joki.presentation.admin.assignments.commands import penugasan_create

        request = SimpleNamespace(state=SimpleNamespace(user={"role": "admin"}), headers={"X-CSRF-Token": "ok"})
        result = SimpleNamespace(
            success=True,
            message="Penugasan berhasil dibuat.",
            penugasan_id=71,
            errors=[],
        )
        with (
            patch("app.portal_joki.presentation.admin.assignments.api.require_admin", return_value={"username": "admin"}),
            patch("app.portal_joki.presentation.admin.assignments.api.require_csrf_token"),
            patch("app.portal_joki.presentation.admin.assignments.commands.require_admin", return_value={"username": "admin"}),
            patch("app.portal_joki.presentation.admin.assignments.commands.require_csrf_token"),
            patch(
                "app.portal_joki.modules.assignments.service.AssignmentService.create",
                return_value=result,
            ) as create,
        ):
            api_response = asyncio.run(
                create_penugasan_api(
                    request=request,
                    payload=CreatePenugasanRequest(
                        tanggal=date(2026, 12, 17),
                        joki_id=8,
                        kloter_id=2,
                        absen_awal=1,
                        absen_akhir=4,
                        target_judul=100,
                        instruksi="Instruksi tugas yang cukup panjang",
                    ),
                )
            )
            web_response = asyncio.run(
                penugasan_create(
                    request=request,
                    tanggal="2026-12-17",
                    joki_id=8,
                    kloter_id=2,
                    absen_awal=1,
                    absen_akhir=4,
                    target_judul=100,
                    instruksi="Instruksi tugas yang cukup panjang",
                    deadline=None,
                    csrf_token="ok",
                )
            )
        self.assertEqual(api_response.status_code, 201)
        self.assertEqual(create.call_count, 2)
        self.assertEqual(create.call_args_list[0].kwargs["created_by"], "admin")
        self.assertEqual(create.call_args_list[1].kwargs["created_by"], "admin")
        self.assertEqual(web_response.status_code, 303)


if __name__ == "__main__":
    unittest.main()
