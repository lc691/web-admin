import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from app.portal_joki.modules.master_joki.service import (
    MasterJokiError,
    MasterJokiService,
)


class MasterJokiServiceTests(unittest.TestCase):
    def test_create_normalizes_values_and_hashes_password(self):
        expected_item = {
            "id": 14,
            "kode": "JOKI14",
            "nama": "Nama Joki",
            "aktif": True,
        }
        with (
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_kode",
                return_value=None,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_nama",
                return_value=None,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.PasswordService.validate",
                return_value={"valid": True, "errors": []},
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.PasswordService.hash",
                return_value="hashed-password",
            ) as hash_password,
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.create",
                return_value=14,
            ) as create,
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_id",
                return_value=expected_item,
            ),
        ):
            result = MasterJokiService.create(
                kode=" joki14 ",
                nama=" Nama Joki ",
                password="StrongPass1",
                no_hp=" 081234567 ",
                keterangan=" Catatan ",
            )

        self.assertEqual(result, expected_item)
        hash_password.assert_called_once_with("StrongPass1")
        self.assertEqual(create.call_args.args[0]["kode"], "JOKI14")
        self.assertEqual(create.call_args.args[0]["nama"], "Nama Joki")
        self.assertEqual(create.call_args.args[0]["password_hash"], "hashed-password")
        self.assertEqual(create.call_args.args[0]["no_hp"], "081234567")
        self.assertEqual(create.call_args.args[0]["keterangan"], "Catatan")

    def test_duplicate_code_stops_create_before_password_validation(self):
        with (
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_kode",
                return_value={"id": 7},
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.PasswordService.validate"
            ) as validate,
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.create"
            ) as create,
        ):
            with self.assertRaises(MasterJokiError) as raised:
                MasterJokiService.create(
                    kode="JOKI07",
                    nama="Joki Tujuh",
                    password="StrongPass1",
                )

        self.assertEqual(raised.exception.code, "conflict")
        validate.assert_not_called()
        create.assert_not_called()

    def test_update_normalizes_and_persists_through_shared_service(self):
        current = {
            "id": 8,
            "kode": "JOKI08",
            "nama": "Nama Lama",
            "no_hp": None,
            "keterangan": None,
            "aktif": True,
        }
        updated = {**current, "kode": "JOKI08B", "nama": "Nama Baru", "aktif": False}
        with (
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_id",
                side_effect=[current, updated],
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_kode",
                return_value=current,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_nama",
                return_value=current,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.update_profile",
                return_value=True,
            ) as update_profile,
        ):
            result = MasterJokiService.update(
                8,
                {
                    "kode": " joki08b ",
                    "nama": " Nama Baru ",
                    "keterangan": "  ",
                    "aktif": False,
                },
            )

        self.assertEqual(result, updated)
        update_profile.assert_called_once_with(
            8,
            {
                "kode": "JOKI08B",
                "nama": "Nama Baru",
                "keterangan": None,
                "aktif": False,
            },
        )


    def test_update_rejects_null_nonnullable_fields(self):
        current = {"id": 5, "kode": "JOKI05", "nama": "Joki Lima"}
        with (
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_id",
                return_value=current,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.update_profile"
            ) as update_profile,
        ):
            with self.assertRaises(MasterJokiError) as raised:
                MasterJokiService.update(5, {"aktif": None})

        self.assertEqual(raised.exception.code, "validation")
        update_profile.assert_not_called()

    def test_legacy_master_joki_web_routes_are_preserved(self):
        from app.main import app

        expected = (
            ("/admin/portal-joki/joki/", "GET"),
            ("/admin/portal-joki/joki/create", "POST"),
            ("/admin/portal-joki/joki/{joki_id}/update", "POST"),
            ("/admin/portal-joki/joki/{joki_id}/update", "PUT"),
            ("/admin/portal-joki/joki/{joki_id}/update", "PATCH"),
            ("/admin/portal-joki/joki/{joki_id}/deactivate", "POST"),
            ("/admin/portal-joki/joki/{joki_id}/restore", "POST"),
            ("/admin/portal-joki/joki/{joki_id}/reset-password", "POST"),
        )
        routes = [
            (route.path, getattr(route, "methods", None) or set())
            for route in app.routes
        ]
        for path, method in expected:
            with self.subTest(path=path, method=method):
                self.assertTrue(any(route_path == path and method in methods for route_path, methods in routes))

    def test_set_status_is_idempotent(self):
        current = {"id": 3, "kode": "JOKI03", "aktif": True}
        with (
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.get_by_id",
                return_value=current,
            ),
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.delete"
            ) as deactivate,
            patch(
                "app.portal_joki.modules.master_joki.service.AuthRepository.restore"
            ) as restore,
        ):
            result = MasterJokiService.set_status(3, True)

        self.assertEqual(result, current)
        deactivate.assert_not_called()
        restore.assert_not_called()

    def test_blank_reset_password_uses_generated_password(self):
        expected = {
            "success": True,
            "generated": True,
            "new_password": "GeneratedPass8",
        }
        with patch(
            "app.portal_joki.modules.master_joki.service.PasswordService.reset",
            return_value=expected,
        ) as reset:
            result = MasterJokiService.reset_password(9, "   ")

        self.assertEqual(result, expected)
        reset.assert_called_once_with(9, None)

    def test_web_and_api_create_adapters_call_same_service(self):
        from app.portal_joki.modules.master_joki.schemas import CreateJokiRequest
        from app.portal_joki.presentation.admin.master_joki.api_routes import (
            create_joki as api_create_joki,
        )
        from app.portal_joki.presentation.admin.master_joki.create import (
            create_joki as web_create_joki,
        )

        request = SimpleNamespace(
            state=SimpleNamespace(
                user={"role": "admin", "_csrf_token": "csrf"},
                session_token="signed-session",
            ),
            headers={"X-CSRF-Token": "csrf"},
        )
        expected = {"id": 21, "kode": "JOKI21", "nama": "Joki Dua Puluh Satu"}
        payload = CreateJokiRequest(
            kode="JOKI21",
            nama="Joki Dua Puluh Satu",
            password="StrongPass1",
        )

        with patch(
            "app.portal_joki.presentation.admin.master_joki.api_routes.MasterJokiService.create",
            return_value=expected,
        ) as api_service:
            api_response = asyncio.run(api_create_joki(request, payload))
        self.assertEqual(api_response.status_code, 201)
        api_service.assert_called_once_with(
            kode="JOKI21",
            nama="Joki Dua Puluh Satu",
            password="StrongPass1",
            no_hp=None,
            keterangan=None,
            harga_per_judul=180,
            max_absen=4,
        )

        with patch(
            "app.portal_joki.presentation.admin.master_joki.create.MasterJokiService.create",
            return_value=expected,
        ) as web_service:
            web_response = asyncio.run(
                web_create_joki(
                    request=request,
                    kode="JOKI21",
                    nama="Joki Dua Puluh Satu",
                    password="StrongPass1",
                    no_hp=None,
                    keterangan=None,
                    harga_per_judul=180,
                    max_absen=4,
                    csrf_token="csrf",
                )
            )
        self.assertEqual(web_response.status_code, 303)
        web_service.assert_called_once_with(
            kode="JOKI21",
            nama="Joki Dua Puluh Satu",
            password="StrongPass1",
            no_hp=None,
            keterangan=None,
            harga_per_judul=180,
            max_absen=4,
        )


if __name__ == "__main__":
    unittest.main()
