"""Read operations shared by Catatan and Rekap interfaces."""
from typing import Any
from app.portal_joki.repositories.recaps.recap_repository import RekapRepository

class RekapService:
    @staticmethod
    def get_total_harian(tanggal: str):
        return RekapRepository.get_total_harian(tanggal=tanggal)

    @staticmethod
    def get_rekap_joki(tanggal: str):
        return RekapRepository.get_rekap_joki(tanggal=tanggal)

    @staticmethod
    def get_rekap_kloter(tanggal: str):
        return RekapRepository.get_rekap_kloter(tanggal=tanggal)

    @staticmethod
    def get_daily_recap(tanggal: str, kelompok: str) -> dict[str, Any]:
        if kelompok == "joki":
            data = RekapService.get_rekap_joki(tanggal)
        elif kelompok == "kloter":
            data = RekapService.get_rekap_kloter(tanggal)
        else:
            raise ValueError("Kelompok rekap tidak dikenal.")
        return {
            "tanggal": tanggal,
            "kelompok": kelompok,
            "summary": RekapService.get_total_harian(tanggal),
            "data": data,
        }
