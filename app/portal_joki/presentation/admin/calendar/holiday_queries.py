"""
Portal Joki - Admin Calendar Holidays
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.holidays.service import (
    HolidayFeatureService as HolidayService,
)
from app.utils.logger import log

router = APIRouter()


@router.get(
    "/holidays",
    name="portal_joki_admin_calendar_holidays",
)
async def holiday_list(
    request: Request,
    year: int = Query(..., ge=1, le=9999, description="Tahun"),
    month: int = Query(..., ge=1, le=12, description="Bulan"),
):
    """
    Get holidays (AJAX).
    """
    log.info(
        f"Admin calendar holidays: year={year}, month={month}"
    )

    try:
        require_admin(request)

        result = HolidayService.month(
            tahun=year,
            bulan=month,
        )

        holiday_payload = result.data if result.success and result.data else {}
        holidays = (
            holiday_payload.get("data", [])
            if isinstance(holiday_payload, dict)
            else holiday_payload if isinstance(holiday_payload, list) else []
        )

        return JSONResponse(
            jsonable_encoder(
                {
                    "success": result.success,
                    "year": year,
                    "month": month,
                    "data": holidays,
                    "total": len(holidays),
                }
            )
        )

        raise
    except Exception as e:
        log.exception(
            "Failed to get admin calendar holidays"
        )

        return JSONResponse(
            {
                "success": False,
                "error": str(e),
            },
            status_code=500,
        )
