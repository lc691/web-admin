"""
Portal Joki - Profile Password Service.

Mengelola perubahan dan reset password Joki.
"""

from typing import Optional, Dict, Any, List
import secrets
import string

from app.core.security import hash_password, verify_password
from app.portal_joki.repositories.profile.profile_repository import (
    ProfileRepository,
)
from app.utils.logger import log


# ==========================================================
# RESULT
# ==========================================================

class PasswordResult:
    """Result object untuk operasi password."""

    def __init__(
        self,
        success: bool,
        message: str,
        data: Optional[Dict[str, Any]] = None,
        errors: Optional[List[str]] = None,
    ):
        self.success = success
        self.message = message
        self.data = data or {}
        self.errors = errors or []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "message": self.message,
            "data": self.data,
            "errors": self.errors,
        }

    @classmethod
    def ok(
        cls,
        message: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> "PasswordResult":
        return cls(True, message, data)

    @classmethod
    def error(
        cls,
        message: str,
        errors: Optional[List[str]] = None,
    ) -> "PasswordResult":
        return cls(False, message, errors=errors)


# ==========================================================
# PASSWORD SERVICE
# ==========================================================

class PasswordService:
    """
    Service manajemen password untuk Profile Joki.

    Tanggung jawab:
    - Mengubah password Joki.
    - Mereset password Joki oleh Admin.
    - Memvalidasi kekuatan password.
    - Menghasilkan password acak.
    - Memeriksa keberadaan password.
    """

    # ------------------------------------------------------
    # CHANGE PASSWORD
    # ------------------------------------------------------

    @staticmethod
    def change(
        *,
        profile: Dict[str, Any],
        old_password: str,
        new_password: str,
        confirm_password: str,
    ) -> PasswordResult:
        """Mengubah password dengan verifikasi password lama."""

        joki_id = profile.get("id")
        log.info(f"Change password attempt: joki_id={joki_id}")

        password_hash = profile.get("password_hash")

        # 1. Pastikan password lama tersedia.
        if not password_hash:
            log.warning(f"No password set: joki_id={joki_id}")
            return PasswordResult.error(
                "Password belum dibuat. Hubungi admin."
            )

        # 2. Verifikasi password lama.
        try:
            if not verify_password(old_password, password_hash):
                log.warning(f"Wrong old password: joki_id={joki_id}")
                return PasswordResult.error("Password lama salah.")

        except Exception as exc:
            log.error(f"Failed to verify password: {exc}")
            return PasswordResult.error(
                f"Gagal verifikasi password: {str(exc)}"
            )

        # 3. Validasi password baru.
        validation = PasswordService.validate_password(new_password)

        if not validation["valid"]:
            log.warning(f"Invalid new password: joki_id={joki_id}")
            return PasswordResult.error(
                validation["message"],
                validation["errors"],
            )

        # 4. Verifikasi konfirmasi password.
        if new_password != confirm_password:
            log.warning(f"Password mismatch: joki_id={joki_id}")
            return PasswordResult.error(
                "Konfirmasi password tidak sama."
            )

        # 5. Pastikan password baru berbeda.
        try:
            if verify_password(new_password, password_hash):
                log.warning(
                    f"New password same as old: joki_id={joki_id}"
                )
                return PasswordResult.error(
                    "Password baru tidak boleh sama dengan password lama."
                )
        except Exception:
            # Mempertahankan perilaku sebelumnya:
            # lanjutkan proses jika pemeriksaan ini gagal.
            pass

        # 6. Simpan password baru.
        try:
            new_password_hash = hash_password(new_password)

            success = ProfileRepository.update_password(
                joki_id,
                new_password_hash,
            )

            if not success:
                log.error(
                    f"Failed to update password: joki_id={joki_id}"
                )
                return PasswordResult.error(
                    "Gagal memperbarui password."
                )

            log.info(
                f"Password changed successfully: joki_id={joki_id}"
            )

            return PasswordResult.ok(
                "Password berhasil diperbarui.",
                {"joki_id": joki_id},
            )

        except Exception as exc:
            log.error(f"Failed to change password: {exc}")
            return PasswordResult.error(
                f"Gagal memperbarui password: {str(exc)}"
            )

    # ------------------------------------------------------
    # RESET PASSWORD
    # ------------------------------------------------------

    @staticmethod
    def reset(
        joki_id: int,
        new_password: Optional[str] = None,
        admin_override: bool = True,
    ) -> PasswordResult:
        """Reset password Joki oleh Admin."""

        log.info(
            f"Reset password attempt: "
            f"joki_id={joki_id}, admin_override={admin_override}"
        )

        # 1. Ambil data Joki.
        try:
            profile = ProfileRepository.get(joki_id)

            if not profile:
                log.warning(f"Joki not found: joki_id={joki_id}")
                return PasswordResult.error("Joki tidak ditemukan.")

        except Exception as exc:
            log.error(f"Failed to get profile: {exc}")
            return PasswordResult.error(
                f"Gagal mengambil data: {str(exc)}"
            )

        # 2. Gunakan password yang diberikan atau generate.
        generated = False

        if new_password is None:
            new_password = PasswordService.generate_strong_password()
            generated = True

        # 3. Validasi password jika override tidak diaktifkan.
        if not admin_override:
            validation = PasswordService.validate_password(new_password)

            if not validation["valid"]:
                return PasswordResult.error(
                    validation["message"],
                    validation["errors"],
                )

        # 4. Simpan password baru.
        try:
            new_password_hash = hash_password(new_password)

            success = ProfileRepository.update_password(
                joki_id,
                new_password_hash,
            )

            if not success:
                log.error(
                    f"Failed to reset password: joki_id={joki_id}"
                )
                return PasswordResult.error(
                    "Gagal mereset password."
                )

            log.info(
                f"Password reset successfully: "
                f"joki_id={joki_id}, generated={generated}"
            )

            message = "Password berhasil direset."

            if generated:
                message += " Password baru: " + new_password

            return PasswordResult.ok(
                message,
                {
                    "joki_id": joki_id,
                    "new_password": new_password if generated else None,
                    "generated": generated,
                    "kode": profile.get("kode"),
                    "nama": profile.get("nama"),
                },
            )

        except Exception as exc:
            log.error(f"Failed to reset password: {exc}")
            return PasswordResult.error(
                f"Gagal mereset password: {str(exc)}"
            )

    # ------------------------------------------------------
    # VALIDATE PASSWORD
    # ------------------------------------------------------

    @staticmethod
    def validate_password(
        password: str,
        min_length: int = 8,
        require_upper: bool = True,
        require_lower: bool = True,
        require_digit: bool = True,
        require_special: bool = False,
    ) -> Dict[str, Any]:
        """Memvalidasi kekuatan password."""

        errors = []

        if len(password) < min_length:
            errors.append(
                f"Password minimal {min_length} karakter."
            )

        if require_upper and not any(c.isupper() for c in password):
            errors.append(
                "Password harus mengandung huruf kapital (A-Z)."
            )

        if require_lower and not any(c.islower() for c in password):
            errors.append(
                "Password harus mengandung huruf kecil (a-z)."
            )

        if require_digit and not any(c.isdigit() for c in password):
            errors.append(
                "Password harus mengandung angka (0-9)."
            )

        special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"

        if require_special and not any(
            c in special_chars for c in password
        ):
            errors.append(
                "Password harus mengandung karakter spesial (!@#$%^&*)."
            )

        # Password umum.
        common_passwords = {
            "password", "12345678", "qwerty123", "admin123",
            "password123", "123456789", "admin", "root",
            "joki123", "abcdefgh", "11111111", "test1234",
            "1234567890", "qwertyuiop", "asdfghjkl", "zxcvbnm",
            "jokipassword", "jokijoki", "12345", "abc123",
            "letmein", "welcome", "monkey", "dragon", "master",
        }

        if password.lower() in common_passwords:
            errors.append(
                "Password terlalu umum/lemah. "
                "Gunakan kombinasi yang lebih unik."
            )

        # Karakter berurutan.
        if len(password) >= 3:
            for index in range(len(password) - 2):
                first = ord(password[index])
                second = ord(password[index + 1])
                third = ord(password[index + 2])

                if second == first + 1 and third == second + 1:
                    errors.append(
                        "Password tidak boleh mengandung urutan "
                        "karakter (abc, 123, dll)."
                    )
                    break

        # Tiga karakter berulang.
        if len(password) >= 3:
            for index in range(len(password) - 2):
                if (
                    password[index]
                    == password[index + 1]
                    == password[index + 2]
                ):
                    errors.append(
                        "Password tidak boleh mengandung 3 karakter "
                        "berulang (aaa, 111, dll)."
                    )
                    break

        valid = len(errors) == 0

        return {
            "valid": valid,
            "errors": errors,
            "message": (
                "Password valid."
                if valid
                else " ".join(errors)
            ),
            "strength": (
                "weak" if len(errors) > 2
                else "medium" if errors
                else "strong"
            ),
        }

    # ------------------------------------------------------
    # GENERATE PASSWORD
    # ------------------------------------------------------

    @staticmethod
    def generate_strong_password(length: int = 10) -> str:
        """Menghasilkan password acak."""

        alphabet = string.ascii_letters + string.digits

        password = "".join(
            secrets.choice(alphabet)
            for _ in range(length)
        )

        if not any(c.isupper() for c in password):
            password = (
                password[:length - 1]
                + secrets.choice(string.ascii_uppercase)
            )

        if not any(c.islower() for c in password):
            password = (
                password[:length - 1]
                + secrets.choice(string.ascii_lowercase)
            )

        if not any(c.isdigit() for c in password):
            password = (
                password[:length - 1]
                + secrets.choice(string.digits)
            )

        log.debug(f"Generated strong password: {'*' * length}")

        return password

    # ------------------------------------------------------
    # PASSWORD STATUS
    # ------------------------------------------------------

    @staticmethod
    def has_password(joki_id: int) -> bool:
        """Memeriksa apakah Joki sudah memiliki password."""

        try:
            profile = ProfileRepository.get(joki_id)

            return bool(
                profile and profile.get("password_hash")
            )

        except Exception as exc:
            log.error(f"Failed to check password: {exc}")
            return False

    @staticmethod
    def get_password_hash(joki_id: int) -> Optional[str]:
        """Mengambil hash password Joki."""

        try:
            profile = ProfileRepository.get(joki_id)

            return (
                profile.get("password_hash")
                if profile
                else None
            )

        except Exception as exc:
            log.error(f"Failed to get password hash: {exc}")
            return None


# ==========================================================
# SINGLETON
# ==========================================================

password_service = PasswordService()
