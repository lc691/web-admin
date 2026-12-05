"""Laporan rentang tanggal dengan ringkasan per status, joki, kloter, dan hari."""

from collections import defaultdict
from datetime import datetime

from fastapi import APIRouter, Query, Request
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.repositories.reports.report_repository import LaporanRepository
from app.utils.logger import log

router = APIRouter()


def _date_value(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return str(value or "")


def _number(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


@router.get("/rentang", name="portal_joki_admin_laporan_rentang")
async def laporan_rentang(
    request: Request,
    start_date: str = Query(..., description="Tanggal mulai YYYY-MM-DD"),
    end_date: str = Query(..., description="Tanggal akhir YYYY-MM-DD"),
):
    """Menghasilkan data detail sekaligus agregasi laporan pada rentang tanggal."""
    try:
        require_admin(request)
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            return JSONResponse({"success": False, "error": "Format tanggal harus YYYY-MM-DD."}, status_code=400)

        if start > end:
            return JSONResponse({"success": False, "error": "Tanggal mulai tidak boleh melewati tanggal akhir."}, status_code=400)

        rows = LaporanRepository.get_for_export(start, end) or []
        status_counts = defaultdict(int)
        joki_summary = {}
        kloter_summary = {}
        daily_summary = {}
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

            for bucket, key in ((joki_summary, joki_key), (kloter_summary, kloter_key), (daily_summary, day_key)):
                item = bucket.setdefault(key, {"jumlah_penugasan": 0, "total_target": 0.0})
                item["jumlah_penugasan"] += 1
                item["total_target"] += target

        return JSONResponse({
            "success": True,
            "periode": {"start_date": start.isoformat(), "end_date": end.isoformat()},
            "summary": {
                "total_penugasan": len(rows),
                "total_target_judul": total_target,
                "status": dict(status_counts),
            },
            "per_joki": joki_summary,
            "per_kloter": kloter_summary,
            "per_hari": daily_summary,
            "data": rows,
        })
    except Exception as exc:
        log.exception("Failed to build date-range report")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)
