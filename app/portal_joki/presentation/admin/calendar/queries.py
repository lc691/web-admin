"""
Portal Joki - Admin Calendar Data
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.calendar.service import (
    CalendarFeatureService as CalendarService,
)
from app.utils.logger import log

router = APIRouter()


@router.get(
    "/data",
    name="portal_joki_admin_calendar_data",
)
async def calendar_data(
    request: Request,
    year: int = Query(..., ge=1, le=9999, description="Tahun"),
    month: int = Query(..., ge=1, le=12, description="Bulan"),
):
    """
    Get calendar data (AJAX).
    """
    log.info(
        f"Admin calendar data: year={year}, month={month}"
    )

    try:
        require_admin(request)

        result = CalendarService.month_admin(
            tahun=year,
            bulan=month,
        )

        return JSONResponse(
            jsonable_encoder(
                {
                    "success": True,
                    "year": result.tahun,
                    "month": result.bulan,
                    "month_name": result.month_name,
                    "calendar": result.calendar,
                    "holidays": result.holidays,
                    "stats": result.stats,
                }
            )
        )

        raise
    except Exception as e:
        log.exception(
            "Failed to get admin calendar data"
        )

        return JSONResponse(
            {
                "success": False,
                "error": str(e),
            },
            status_code=500,
        )
