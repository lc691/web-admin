"""Application service for Admin Master Joki."""

from typing import Any, Optional

from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.services.auth.password_service import PasswordService
from app.utils.logger import log


class MasterJokiError(Exception):
    """Expected Master Joki use-case error, independent of HTTP."""

    def __init__(
        self,
        code: str,
        message: str,
        errors: Optional[list[str]] = None,
    ):
        super().__init__(message)
        self.code = code
        self.message = message
        self.errors = errors or []


class MasterJokiService:
    """Business operations shared by Web and JSON API adapters."""

    @staticmethod
    def list(
        *,
        q: Optional[str] = None,
        status: str = "all",
        page: int = 1,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        items = AuthRepository.get_all(
            limit=limit,
            offset=(page - 1) * limit,
            active_only=status == "active",
            inactive_only=status == "inactive",
            order_by="id",
            order_dir="DESC",
        )
        if q:
            keyword = q.lower().strip()
            items = [
                item for item in items
                if keyword in str(item.get("nama", "")).lower()
                or keyword in str(item.get("kode", "")).lower()
                or keyword in str(item.get("no_hp", "")).lower()
            ]
        return items

    @staticmethod
    def get(joki_id: int) -> dict[str, Any]:
        item = AuthRepository.get_by_id(joki_id)
        if not item:
            raise MasterJokiError("not_found", "Joki tidak ditemukan.")
        return item

    @staticmethod
    def _ensure_unique(
        kode: str,
        nama: str,
        exclude_id: Optional[int] = None,
    ) -> None:
        existing_code = AuthRepository.get_by_kode(kode)
        if existing_code and existing_code.get("id") != exclude_id:
            raise MasterJokiError("conflict", "Kode Joki sudah digunakan.")

        existing_name = AuthRepository.get_by_nama(nama)
        if existing_name and existing_name.get("id") != exclude_id:
            raise MasterJokiError("conflict", "Nama Joki sudah digunakan.")

    @classmethod
    def create(
        cls,
        *,
        kode: str,
        nama: str,
        password: str,
        no_hp: Optional[str] = None,
        keterangan: Optional[str] = None,
        harga_per_judul: float = 180,
        max_absen: int = 4,
    ) -> dict[str, Any]:
        kode = kode.strip().upper()
        nama = nama.strip()
        if not kode or not nama:
            raise MasterJokiError("validation", "Kode dan nama Joki wajib diisi.")

        cls._ensure_unique(kode, nama)
        validation = PasswordService.validate(password)
        if not validation["valid"]:
            raise MasterJokiError(
                "password_invalid",
                validation["message"],
                validation.get("errors"),
            )

        joki_id = AuthRepository.create({
            "kode": kode,
            "nama": nama,
            "password_hash": PasswordService.hash(password),
            "no_hp": no_hp.strip() or None if no_hp else None,
            "keterangan": keterangan.strip() or None if keterangan else None,
            "aktif": True,
            "harga_per_judul": harga_per_judul,
            "max_absen": max_absen,
        })
        if not joki_id:
            raise MasterJokiError("operation_failed", "Joki gagal dibuat.")

        item = AuthRepository.get_by_id(joki_id)
        if not item:
            raise MasterJokiError("operation_failed", "Joki dibuat, tetapi datanya gagal dimuat.")
        log.info("Master Joki created: id=%s", joki_id)
        return item

    @classmethod
    def update(cls, joki_id: int, data: dict[str, Any]) -> dict[str, Any]:
        current = cls.get(joki_id)
        allowed = {
            "kode",
            "nama",
            "no_hp",
            "keterangan",
            "harga_per_judul",
            "max_absen",
            "aktif",
        }
        unknown = set(data) - allowed
        if unknown:
            raise MasterJokiError("validation", "Field perubahan Joki tidak dikenal.")
        if not data:
            raise MasterJokiError("validation", "Tidak ada data yang diubah.")
        if any(
            value is None and key not in {"no_hp", "keterangan"}
            for key, value in data.items()
        ):
            raise MasterJokiError("validation", "Field Joki tidak boleh kosong.")

        if "kode" in data:
            data["kode"] = data["kode"].strip().upper()
        if "nama" in data:
            data["nama"] = data["nama"].strip()
        if not data.get("kode", current["kode"]) or not data.get("nama", current["nama"]):
            raise MasterJokiError("validation", "Kode dan nama Joki wajib diisi.")
        if "no_hp" in data and data["no_hp"] is not None:
            data["no_hp"] = data["no_hp"].strip() or None
        if "keterangan" in data and data["keterangan"] is not None:
            data["keterangan"] = data["keterangan"].strip() or None

        cls._ensure_unique(
            data.get("kode", current["kode"]),
            data.get("nama", current["nama"]),
            exclude_id=joki_id,
        )
        if not AuthRepository.update_profile(joki_id, data):
            raise MasterJokiError("operation_failed", "Data Joki gagal diperbarui.")

        item = AuthRepository.get_by_id(joki_id)
        if not item:
            raise MasterJokiError("operation_failed", "Data Joki gagal dimuat setelah diperbarui.")
        log.info("Master Joki updated: id=%s", joki_id)
        return item

    @classmethod
    def set_status(cls, joki_id: int, aktif: bool) -> dict[str, Any]:
        current = cls.get(joki_id)
        if bool(current.get("aktif")) == aktif:
            return current

        changed = (
            AuthRepository.restore(joki_id)
            if aktif
            else AuthRepository.delete(joki_id, hard_delete=False)
        )
        if not changed:
            raise MasterJokiError("operation_failed", "Status Joki gagal diubah.")

        item = AuthRepository.get_by_id(joki_id)
        if not item:
            raise MasterJokiError("operation_failed", "Data Joki gagal dimuat setelah status diubah.")
        log.info("Master Joki status changed: id=%s, aktif=%s", joki_id, aktif)
        return item

    @staticmethod
    def reset_password(
        joki_id: int,
        new_password: Optional[str] = None,
    ) -> dict[str, Any]:
        result = PasswordService.reset(
            joki_id,
            new_password.strip() if new_password and new_password.strip() else None,
        )
        if result.get("success"):
            return result

        message = result.get("message", "Password Joki gagal direset.")
        code = "not_found" if message == "Joki tidak ditemukan." else "validation"
        if not result.get("errors") and code == "validation":
            code = "operation_failed"
        raise MasterJokiError(code, message, result.get("errors"))
