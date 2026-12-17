"""
Portal Joki - Login Service

Tanggung jawab:
- Autentikasi login Joki.
- Memeriksa status aktif.
- Memverifikasi password melalui PasswordService.
- Memperbarui informasi login.
- Menyediakan compatibility method untuk pemanggilan lama.
"""

from typing import Optional, Dict, Any
from datetime import datetime

from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.services.auth.password_service import PasswordService
from app.utils.logger import log


# ==========================================================
# RESULT
# ==========================================================

class LoginResult:
    """Hasil proses autentikasi."""

    def __init__(
        self,
        success: bool,
        message: str,
        user: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
    ):
        self.success = success
        self.message = message
        self.user = user
        self.data = data or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "message": self.message,
            "user": self.user,
            "data": self.data,
        }

    @classmethod
    def success_result(
        cls,
        message: str,
        user: Optional[Dict[str, Any]] = None,
    ) -> "LoginResult":
        return cls(True, message, user)

    @classmethod
    def error(cls, message: str) -> "LoginResult":
        return cls(False, message)


# ==========================================================
# LOGIN SERVICE
# ==========================================================

class LoginService:
    """Service autentikasi Joki."""

    @staticmethod
    def login(
        kode: str,
        password: str,
        ip_address: Optional[str] = None,
    ) -> LoginResult:

        if not isinstance(kode, str) or not kode.strip():
            return LoginResult.error("Kode joki harus diisi.")

        if not isinstance(password, str) or not password:
            return LoginResult.error("Password harus diisi.")

        kode = kode.strip().upper()

        log.info(
            "Login attempt: %s | IP: %s",
            kode,
            ip_address or "unknown",
        )

        # 1. Cari pengguna
        user = AuthRepository.get_by_kode(kode)

        if not user:
            log.warning("Login failed: kode not found - %s", kode)
            return LoginResult.error("Kode joki tidak ditemukan.")

        # 2. Periksa status aktif
        if not user.get("aktif", False):
            log.warning("Login failed: inactive user - %s", kode)
            return LoginResult.error(
                "Joki sudah dinonaktifkan. Hubungi admin."
            )

        # 3. Periksa keberadaan password
        password_hash = user.get("password_hash")

        if not password_hash:
            log.warning("Login failed: no password set - %s", kode)
            return LoginResult.error(
                "Password belum dibuat. Hubungi admin."
            )

        # 4. Verifikasi password
        if not PasswordService.verify(password, password_hash):
            log.warning("Login failed: wrong password - %s", kode)
            return LoginResult.error("Password salah.")

        # 5. Update waktu login
        user_id = user["id"]

        try:
            AuthRepository.update_last_login(user_id)
        except Exception:
            # Tetap mempertahankan perilaku lama:
            # kegagalan update last_login tidak membatalkan login.
            log.exception(
                "Failed to update last_login for %s",
                kode,
            )

        # 6. Ambil data terbaru
        refreshed_user = AuthRepository.get_by_id(user_id)

        if refreshed_user:
            user = refreshed_user

        # 7. Hilangkan informasi sensitif
        safe_user = {
            key: value
            for key, value in user.items()
            if key != "password_hash"
        }

        log.info(
            "Login successful: %s | ID: %s",
            kode,
            user_id,
        )

        return LoginResult.success_result(
            "Login berhasil.",
            safe_user,
        )

    # ======================================================
    # COMPATIBILITY METHODS
    # ======================================================

    @staticmethod
    def change_password(
        joki_id: int,
        password_baru: str,
        old_password: Optional[str] = None,
    ) -> LoginResult:

        result = PasswordService.change(
            joki_id=joki_id,
            password_baru=password_baru,
            password_lama=old_password,
        )

        if result.get("success"):
            return LoginResult.success_result(
                result.get("message", "Password berhasil diubah.")
            )

        return LoginResult.error(
            result.get("message", "Gagal mengubah password.")
        )

    @staticmethod
    def verify_password(
        plain_password: str,
        password_hash: str,
    ) -> bool:
        return PasswordService.verify(
            plain_password,
            password_hash,
        )

    @staticmethod
    def hash_password(password: str) -> str:
        return PasswordService.hash(password)

    @staticmethod
    def validate_password(
        password: str,
        min_length: int = 8,
    ) -> Dict[str, Any]:

        return PasswordService.validate(
            password,
            min_length=min_length,
        )

    @staticmethod
    def reset_password(
        joki_id: int,
        new_password: Optional[str] = None,
    ) -> LoginResult:

        result = PasswordService.reset(
            joki_id=joki_id,
            new_password=new_password,
        )

        if not result.get("success"):
            return LoginResult.error(
                result.get("message", "Gagal mereset password.")
            )

        new_password_result = (
            result.get("new_password")
            if result.get("generated")
            else new_password
        )

        return LoginResult(
            success=True,
            message=result.get("message", "Password berhasil direset."),
            user=result.get("user"),
            data={
                "new_password": new_password_result,
            },
        )

    @staticmethod
    def get_joki_session_data(
        user: Dict[str, Any],
    ) -> Dict[str, Any]:

        if not user:
            return {}

        return {
            "id": user.get("id"),
            "kode": user.get("kode"),
            "nama": user.get("nama"),
            "no_hp": user.get("no_hp"),
            "role": "joki",
            "login_time": datetime.now().isoformat(),
        }


# ==========================================================
# SINGLETON
# ==========================================================

login_service = LoginService()
