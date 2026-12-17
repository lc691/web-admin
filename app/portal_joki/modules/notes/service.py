"""Business operations shared by Catatan web and Android adapters."""
from collections.abc import Iterable
from typing import Any
from app.portal_joki.repositories.master.joki_repository import JokiRepository
from app.portal_joki.repositories.master.kloter_repository import KloterRepository
from app.portal_joki.repositories.notes.note_repository import CatatanRepository

class CatatanNotFound(LookupError):
    """Raised when a Catatan row does not exist."""

class CatatanService:
    @staticmethod
    def list_by_date(*, tanggal: str, page: int = 1, per_page: int = 20) -> dict:
        return CatatanRepository.get_all(tanggal=tanggal, page=page, per_page=per_page)

    @staticmethod
    def get_daily_page(*, tanggal: str, page: int = 1, per_page: int = 20) -> dict[str, Any]:
        result = CatatanService.list_by_date(tanggal=tanggal, page=page, per_page=per_page)
        available_assignments = CatatanRepository.get_available_assignments(tanggal=tanggal)
        summary = CatatanRepository.get_summary_by_date(tanggal)
        return {
            "pagination": result,
            "summary": summary,
            "available_assignments": available_assignments,
            "joki": JokiRepository.get_active(),
            "kloter": KloterRepository.get_active(),
            "assignment_stats": {
                "total_penugasan": len(available_assignments) + result["total"],
                "belum_dicatat": len(available_assignments),
                "sudah_dicatat": result["total"],
            },
        }

    @staticmethod
    def create_from_assignment(penugasan_id: int, keterangan: str = "") -> int:
        return CatatanRepository.create_from_assignment(penugasan_id, (keterangan or "").strip())

    @staticmethod
    def get_by_id(catatan_id: int):
        return CatatanRepository.get_by_id(catatan_id)

    @staticmethod
    def delete(catatan_id: int) -> dict:
        item = CatatanRepository.get_by_id(catatan_id)
        if item is None:
            raise CatatanNotFound(catatan_id)
        CatatanRepository.delete(catatan_id)
        return item

    @staticmethod
    def bulk_delete(ids: Iterable[int | str]) -> dict[str, Any]:
        normalized: list[int] = []
        for value in ids:
            if isinstance(value, bool):
                raise ValueError("Daftar ID Catatan tidak valid.")
            raw_value = str(value).strip()
            if not raw_value.isdigit() or int(raw_value) <= 0:
                raise ValueError("Daftar ID Catatan tidak valid.")
            normalized.append(int(raw_value))
        normalized = list(dict.fromkeys(normalized))
        if not normalized:
            raise ValueError("Daftar ID Catatan tidak valid.")
        first_item = CatatanRepository.get_by_id(normalized[0])
        deleted = CatatanRepository.bulk_delete(normalized)
        return {
            "deleted": deleted,
            "requested": len(normalized),
            "tanggal": first_item["tanggal"] if first_item else None,
        }
