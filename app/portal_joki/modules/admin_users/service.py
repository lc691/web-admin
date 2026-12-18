"""Business rules for Portal Joki web-admin accounts."""
import re
from typing import Any, Dict, List, Optional
from psycopg2 import IntegrityError
from app.core.auth import hash_password, verify_password
from app.core.config import settings
from app.portal_joki.repositories.admin_users.admin_user_repository import AdminUserRepository

USERNAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._@-]{2,79}$")
MIN_ADMIN_PASSWORD_LENGTH = 12

class AdminUserService:
    @staticmethod
    def _normalize_username(username: str) -> str:
        value = (username or "").strip().lower()
        if not USERNAME_PATTERN.fullmatch(value):
            raise ValueError("Username harus 3-80 karakter: huruf, angka, titik, @, _ atau -.")
        if value == (settings.ADMIN_USERNAME or "").strip().lower():
            raise ValueError("Username ini sudah digunakan oleh akun utama.")
        return value

    @staticmethod
    def _validate_name(full_name: str) -> str:
        value = (full_name or "").strip()
        if not value:
            raise ValueError("Nama pengguna wajib diisi.")
        if len(value) > 120:
            raise ValueError("Nama pengguna maksimal 120 karakter.")
        return value

    @staticmethod
    def _validate_password(password: str) -> str:
        if not password or len(password) < MIN_ADMIN_PASSWORD_LENGTH:
            raise ValueError("Password Admin minimal 12 karakter.")
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password maksimal 72 byte sesuai batas bcrypt.")
        return password

    @classmethod
    def list_all(cls) -> List[Dict[str, Any]]:
        return AdminUserRepository.list_all()

    @classmethod
    def authenticate(cls, username: str, password: str) -> Optional[Dict[str, Any]]:
        normalized = (username or "").strip().lower()
        if not normalized or not password:
            return None
        account = AdminUserRepository.get_by_username(normalized)
        if not account or not account.get("is_active"):
            return None
        if not verify_password(password, account.get("password_hash", "")):
            return None
        AdminUserRepository.update_last_login(int(account["id"]))
        return {
            "user_id": int(account["id"]), "username": account["username"],
            "full_name": account["full_name"], "auth_source": "portal_joki_admin_users",
        }

    @classmethod
    def create(cls, *, full_name: str, username: str, password: str,
               actor_username: str) -> Dict[str, Any]:
        name = cls._validate_name(full_name)
        normalized = cls._normalize_username(username)
        clean_password = cls._validate_password(password)
        if AdminUserRepository.get_by_username(normalized):
            raise ValueError("Username sudah digunakan.")
        try:
            return AdminUserRepository.create(
                username=normalized, full_name=name,
                password_hash=hash_password(clean_password),
                created_by_username=actor_username[:80],
            )
        except IntegrityError as exc:
            raise ValueError("Username sudah digunakan.") from exc

    @classmethod
    def update_profile(cls, user_id: int, *, full_name: str, username: str) -> Dict[str, Any]:
        if not AdminUserRepository.get_by_id(user_id):
            raise ValueError("Akun Admin tidak ditemukan.")
        name = cls._validate_name(full_name)
        normalized = cls._normalize_username(username)
        duplicate = AdminUserRepository.get_by_username(normalized)
        if duplicate and int(duplicate["id"]) != user_id:
            raise ValueError("Username sudah digunakan.")
        try:
            result = AdminUserRepository.update_profile(user_id, username=normalized, full_name=name)
        except IntegrityError as exc:
            raise ValueError("Username sudah digunakan.") from exc
        if not result:
            raise ValueError("Akun Admin tidak ditemukan.")
        return result

    @staticmethod
    def set_active(user_id: int, is_active: bool, actor_id: Optional[int]) -> Dict[str, Any]:
        if not is_active and actor_id == user_id:
            raise ValueError("Akun yang sedang digunakan tidak dapat dinonaktifkan.")
        result = AdminUserRepository.set_active(user_id, is_active)
        if not result:
            raise ValueError("Akun Admin tidak ditemukan.")
        return result

    @classmethod
    def reset_password(cls, user_id: int, password: str) -> None:
        clean_password = cls._validate_password(password)
        if not AdminUserRepository.get_by_id(user_id):
            raise ValueError("Akun Admin tidak ditemukan.")
        if not AdminUserRepository.set_password(user_id, hash_password(clean_password)):
            raise ValueError("Gagal memperbarui password.")
