"""Shared report operations and application services."""

from collections import defaultdict
from datetime import date, datetime
from typing import Any

from app.portal_joki.modules.reports.daily import HarianService
from app.portal_joki.modules.reports.monthly import BulananService
from app.portal_joki.modules.reports.statistics import StatistikService
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.repositories.reports.report_repository import LaporanRepository


def _date_value(value: Any) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value or "")


def _number(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


class ReportsFeatureService:
    """Report queries shared by web and Android presentation adapters."""

    @staticmethod
    def get_export_rows(start: date, end: date) -> list[dict[str, Any]]:
        return LaporanRepository.get_for_export(start, end) or []

    @staticmethod
    def get_active_joki() -> list[dict[str, Any]]:
        return AuthRepository.get_active() or []

    @staticmethod
    def get_date_range_report(start: date, end: date) -> dict[str, Any]:
        rows = ReportsFeatureService.get_export_rows(start, end)
        status_counts: defaultdict[int, int] = defaultdict(int)
        joki_summary: dict[str, dict[str, Any]] = {}
        kloter_summary: dict[str, dict[str, Any]] = {}
        daily_summary: dict[str, dict[str, Any]] = {}
        total_target = 0.0

        for raw in rows:
            row = dict(raw)
            status = int(row.get("status") or 0)
            status_counts[status] += 1
            target = _number(row.get("target_judul"))
            total_target += target
            joki_key = str(row.get("joki_nama") or "Tanpa Joki")
            kloter_key = str(row.get("kloter_nama") or "Tanpa Kloter")
            day_key = _date_value(row.get("tanggal"))

            for bucket, key in (
                (joki_summary, joki_key),
                (kloter_summary, kloter_key),
                (daily_summary, day_key),
            ):
                item = bucket.setdefault(
                    key,
                    {"jumlah_penugasan": 0, "total_target": 0.0},
                )
                item["jumlah_penugasan"] += 1
                item["total_target"] += target

        return {
            "periode": {
                "start_date": start.isoformat(),
                "end_date": end.isoformat(),
            },
            "summary": {
                "total_penugasan": len(rows),
                "total_target_judul": total_target,
                "status": dict(status_counts),
            },
            "per_joki": joki_summary,
            "per_kloter": kloter_summary,
            "per_hari": daily_summary,
            "data": rows,
        }


__all__ = [
    "BulananService",
    "HarianService",
    "ReportsFeatureService",
    "StatistikService",
]
