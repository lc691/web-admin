"""Laporan rentang tanggal dengan ringkasan per status, joki, kloter, dan hari."""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.reports.service import ReportsFeatureService
from app.utils.logger import log

router = APIRouter()


@router.get("/rentang", name="portal_joki_admin_laporan_rentang")
async def laporan_rentang(
    request: Request,
    start_date: str = Query(..., description="Tanggal mulai YYYY-MM-DD"),
    end_date: str = Query(..., description="Tanggal akhir YYYY-MM-DD"),
):
    """Menghasilkan detail dan agregasi laporan pada rentang tanggal."""
    try:
        require_admin(request)
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            return JSONResponse(
                {"success": False, "error": "Format tanggal harus YYYY-MM-DD."},
                status_code=400,
            )

        if start > end:
            return JSONResponse(
                {
                    "success": False,
                    "error": "Tanggal mulai tidak boleh melewati tanggal akhir.",
                },
                status_code=400,
            )

        return JSONResponse(
            jsonable_encoder(
                {"success": True, **ReportsFeatureService.get_date_range_report(start, end)}
            )
        )
    except HTTPException:
        raise
    except Exception as exc:
        log.exception("Failed to build date-range report")
        return JSONResponse(
            {"success": False, "error": str(exc)},
            status_code=500,
        )
