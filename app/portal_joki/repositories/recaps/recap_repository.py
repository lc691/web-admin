"""Backward-compatible facade for the modular Rekap repository.

Existing imports and method names are intentionally preserved.
"""
from typing import Optional

"""Backward-compatible facade for the modular Rekap repository."""

from typing import Optional

from app.portal_joki.repositories.recaps import (
    summary_repository as summary,
    joki_repository as joki,
    kloter_repository as kloter,
    detail_repository as details,
    export_repository as export,
    trend_repository as trend,
)

from app.portal_joki.repositories.recaps.common_queries import (
    validate_period,
    build_filter,
)

class RekapRepository:
    @staticmethod
    def _validate_period(periode: str) -> str:

        return validate_period(periode)

    @staticmethod
    def _build_filter(periode="harian", tanggal=None, bulan=None, tahun=None, alias="c"):
        return build_filter(periode, tanggal, bulan, tahun, alias)

    @staticmethod
    def get_today():
        return summary.get_today()

    @staticmethod
    def _get_total(periode, tanggal=None, bulan=None, tahun=None):
        return summary.get_total(periode, tanggal, bulan, tahun)

    @staticmethod
    def get_total_harian(tanggal: str):
        return summary.get_total("harian", tanggal=tanggal)

    @staticmethod
    def get_total_bulanan(bulan: int, tahun: int):
        return summary.get_total("bulanan", bulan=bulan, tahun=tahun)

    @staticmethod
    def get_total_tahunan(tahun: int):
        return summary.get_total("tahunan", tahun=tahun)

    @staticmethod
    def _get_rekap_joki(periode, tanggal=None, bulan=None, tahun=None, limit=None):
        return joki.get_rekap(periode, tanggal, bulan, tahun, limit)

    @staticmethod
    def get_rekap_joki(tanggal: str, limit: Optional[int] = None):
        return joki.get_rekap("harian", tanggal=tanggal, limit=limit)

    @staticmethod
    def get_rekap_bulanan(bulan: int, tahun: int, limit: Optional[int] = None):
        return joki.get_rekap("bulanan", bulan=bulan, tahun=tahun, limit=limit)

    @staticmethod
    def get_rekap_tahunan(tahun: int, limit: Optional[int] = None):
        return joki.get_rekap("tahunan", tahun=tahun, limit=limit)

    @staticmethod
    def get_rekap_kloter(periode="harian", tanggal=None, bulan=None, tahun=None, limit=None):
        return kloter.get_rekap(periode, tanggal, bulan, tahun, limit)

    @staticmethod
    def get_detail_joki(joki_id, periode="harian", tanggal=None, bulan=None, tahun=None):
        return details.get_detail_joki(joki_id, periode, tanggal, bulan, tahun)

    @staticmethod
    def get_detail_kloter(kloter_id, periode="harian", tanggal=None, bulan=None, tahun=None):
        return details.get_detail_kloter(kloter_id, periode, tanggal, bulan, tahun)

    @staticmethod
    def export_rekap(periode="harian", tanggal=None, bulan=None, tahun=None):
        return export.export_rekap(periode, tanggal, bulan, tahun)

    @staticmethod
    def get_trend(tahun, bulan=None):
        return trend.get_trend(tahun, bulan)


__all__ = ["RekapRepository"]
