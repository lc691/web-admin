"""Application service for Admin Master Kloter."""

from typing import Any, Optional

from app.portal_joki.repositories.master.kloter_repository import KloterRepository
from app.utils.logger import log


class KloterError(Exception):
    """Expected Kloter use-case error, independent of HTTP."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


class KloterService:
    """Business operations shared by Web and JSON API adapters."""

    @staticmethod
    def get_all(keyword: Optional[str] = None) -> list[dict[str, Any]]:
        return KloterRepository.get_all(keyword=keyword)

    @staticmethod
    def list_paginated(
        *,
        keyword: Optional[str] = None,
        page: int = 1,
        per_page: int = 10,
    ) -> dict[str, Any]:
        return KloterRepository.get_all_paginated(
            keyword=keyword,
            page=page,
            per_page=per_page,
        )

    @staticmethod
    def statistics() -> dict[str, Any]:
        return KloterRepository.get_statistics()

    @staticmethod
    def get(kloter_id: int) -> dict[str, Any]:
        item = KloterRepository.get_by_id(kloter_id)
        if not item:
            raise KloterError("not_found", "Kloter tidak ditemukan.")
        return item

    @staticmethod
    def _ensure_unique(
        kode: str,
        nama: str,
        exclude_id: Optional[int] = None,
    ) -> None:
        if KloterRepository.exists_kode(kode, exclude_id=exclude_id):
            raise KloterError("conflict", "Kode sudah digunakan.")
        if KloterRepository.exists_nama(nama, exclude_id=exclude_id):
            raise KloterError("conflict", "Nama sudah digunakan.")

    @classmethod
    def create(
        cls,
        *,
        kode: str,
        nama: str,
        keterangan: str = "",
        urutan: int = 0,
        aktif: bool = True,
    ) -> dict[str, Any]:
        kode = kode.strip()
        nama = nama.strip()
        if not kode or not nama:
            raise KloterError("validation", "Kode dan nama Kloter wajib diisi.")

        cls._ensure_unique(kode, nama)
        kloter_id = KloterRepository.create(
            kode=kode,
            nama=nama,
            keterangan=keterangan.strip(),
            urutan=urutan,
            aktif=aktif,
        )
        if not kloter_id:
            raise KloterError("operation_failed", "Kloter gagal dibuat.")

        item = KloterRepository.get_by_id(kloter_id)
        if not item:
            raise KloterError(
                "operation_failed",
                "Kloter dibuat, tetapi datanya gagal dimuat.",
            )
        log.info("Master Kloter created: id=%s", kloter_id)
        return item

    @classmethod
    def update(
        cls,
        kloter_id: int,
        *,
        kode: str,
        nama: str,
        keterangan: str = "",
        urutan: int = 0,
        aktif: bool = True,
    ) -> dict[str, Any]:
        cls.get(kloter_id)
        kode = kode.strip()
        nama = nama.strip()
        if not kode or not nama:
            raise KloterError("validation", "Kode dan nama Kloter wajib diisi.")

        cls._ensure_unique(kode, nama, exclude_id=kloter_id)
        KloterRepository.update(
            kloter_id=kloter_id,
            kode=kode,
            nama=nama,
            keterangan=keterangan.strip(),
            urutan=urutan,
            aktif=aktif,
        )
        item = KloterRepository.get_by_id(kloter_id)
        if not item:
            raise KloterError(
                "operation_failed",
                "Kloter gagal dimuat setelah diperbarui.",
            )
        log.info("Master Kloter updated: id=%s", kloter_id)
        return item

    @classmethod
    def set_status(cls, kloter_id: int, aktif: bool) -> dict[str, Any]:
        current = cls.get(kloter_id)
        if bool(current.get("aktif")) == aktif:
            return current

        updated = KloterRepository.bulk_update_status([kloter_id], aktif)
        if updated < 1:
            raise KloterError("operation_failed", "Status Kloter gagal diubah.")

        item = KloterRepository.get_by_id(kloter_id)
        if not item:
            raise KloterError(
                "operation_failed",
                "Kloter gagal dimuat setelah status diubah.",
            )
        log.info("Master Kloter status changed: id=%s, aktif=%s", kloter_id, aktif)
        return item

    @classmethod
    def toggle_status(cls, kloter_id: int) -> dict[str, Any]:
        cls.get(kloter_id)
        new_status = KloterRepository.toggle_status(kloter_id)
        if new_status is None:
            raise KloterError("operation_failed", "Status Kloter gagal diubah.")
        return cls.get(kloter_id)

    @classmethod
    def delete(cls, kloter_id: int) -> int:
        cls.get(kloter_id)
        KloterRepository.delete(kloter_id)
        log.info("Master Kloter deleted: id=%s", kloter_id)
        return kloter_id

    @staticmethod
    def _normalize_ids(ids: list[int]) -> list[int]:
        normalized = list(dict.fromkeys(ids))
        if not normalized or any(kloter_id <= 0 for kloter_id in normalized):
            raise KloterError("validation", "Daftar ID Kloter tidak valid.")
        return normalized

    @classmethod
    def bulk_delete(cls, ids: list[int]) -> dict[str, Any]:
        normalized = cls._normalize_ids(ids)
        deleted = 0
        failed = []

        for kloter_id in normalized:
            try:
                if not KloterRepository.get_by_id(kloter_id):
                    failed.append({"id": kloter_id, "reason": "not_found"})
                    continue
                KloterRepository.delete(kloter_id)
                deleted += 1
            except Exception:
                log.exception("Failed to delete Kloter ID %s", kloter_id)
                failed.append({"id": kloter_id, "reason": "delete_failed"})

        return {"deleted": deleted, "failed": failed}

    @classmethod
    def bulk_update_status(cls, ids: list[int], aktif: bool) -> int:
        normalized = cls._normalize_ids(ids)
        return KloterRepository.bulk_update_status(normalized, aktif)
