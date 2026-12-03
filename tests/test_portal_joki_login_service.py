import unittest
from unittest.mock import patch

from app.portal_joki.services.auth.login import LoginService


class LoginServiceTests(unittest.TestCase):
    @patch("app.portal_joki.services.auth.login.AuthRepository.get_by_kode")
    @patch("app.portal_joki.services.auth.login.verify_password")
    def test_login_success_uses_shared_verifier(self, verify, get_by_kode):
        verify.return_value = True
        get_by_kode.return_value = {
            "id": 17, "kode": "ELG", "nama": "Joki ELG",
            "aktif": True, "password_hash": "$2b$fake-hash",
        }
        with patch("app.portal_joki.services.auth.login.AuthRepository.update_last_login", return_value=True), \
             patch("app.portal_joki.services.auth.login.AuthRepository.get_by_id", return_value={
                 "id": 17, "kode": "ELG", "nama": "Joki ELG", "aktif": True
             }):
            result = LoginService.login(" elg ", "plain-password", "127.0.0.1")
        self.assertTrue(result.success)
        self.assertEqual(result.user["id"], 17)
        verify.assert_called_once_with("plain-password", "$2b$fake-hash")

    @patch("app.portal_joki.services.auth.login.AuthRepository.get_by_kode")
    @patch("app.portal_joki.services.auth.login.verify_password", return_value=False)
    def test_wrong_password_is_rejected(self, verify, get_by_kode):
        get_by_kode.return_value = {
            "id": 17, "kode": "ELG", "nama": "Joki ELG",
            "aktif": True, "password_hash": "$2b$fake-hash",
        }
        result = LoginService.login("ELG", "wrong-password")
        self.assertFalse(result.success)
        self.assertEqual(result.message, "Password salah.")
        verify.assert_called_once()

    @patch("app.portal_joki.services.auth.login.AuthRepository.get_by_kode", return_value=None)
    def test_unknown_code_is_rejected(self, get_by_kode):
        result = LoginService.login("UNKNOWN", "password")
        self.assertFalse(result.success)
        self.assertEqual(result.message, "Kode joki tidak ditemukan.")

    @patch("app.portal_joki.services.auth.login.AuthRepository.get_by_kode")
    @patch("app.portal_joki.services.auth.login.verify_password", side_effect=ValueError("bad hash"))
    def test_malformed_hash_is_reported_as_verification_error(self, verify, get_by_kode):
        get_by_kode.return_value = {
            "id": 17, "kode": "ELG", "nama": "Joki ELG",
            "aktif": True, "password_hash": "not-a-valid-hash",
        }
        result = LoginService.login("ELG", "password")
        self.assertFalse(result.success)
        self.assertEqual(result.message, "Terjadi kesalahan verifikasi password.")


if __name__ == "__main__":
    unittest.main()
