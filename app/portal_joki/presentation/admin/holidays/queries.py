"""Read-only AJAX routes for holiday data."""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.holidays.service import (
    HolidayFeatureService as HolidayService,
)
from app.utils.logger import log

from app.portal_joki.presentation.admin.holidays.helpers import extract_rows, parse_iso_date


router = APIRouter()


@router.get("/detail", name="portal_joki_admin_holiday_detail")
async def holiday_detail(request: Request, holiday_id: int = Query(..., description="ID holiday")):
    log.info(f"Get holiday detail: ID={holiday_id}")
    try:
        require_admin(request)
        result = HolidayService.detail(holiday_id)
        if result.success:
            return JSONResponse(jsonable_encoder({"success": True, "data": result.data}))
        return JSONResponse({"success": False, "error": result.message}, status_code=404)
    except HTTPException:
        raise
    except Exception as exc:
        log.error(f"Failed to get holiday detail: {exc}")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)


@router.get("/upcoming", name="portal_joki_admin_holiday_upcoming")
async def holiday_upcoming(request: Request, days: int = Query(30, ge=1, description="Jumlah hari ke depan")):
    log.info(f"Get upcoming holidays: days={days}")
    try:
        require_admin(request)
        result = HolidayService.upcoming(days)
        if result.success:
            return JSONResponse(jsonable_encoder({"success": True, "data": result.data, "days": days}))
        return JSONResponse({"success": False, "error": result.message}, status_code=400)
    except HTTPException:
        raise
    except Exception as exc:
        log.error(f"Failed to get upcoming holidays: {exc}")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)


@router.get("/yearly", name="portal_joki_admin_holiday_yearly")
async def holiday_yearly(request: Request, year: int = Query(..., ge=1, le=9999, description="Tahun")):
    log.info(f"Get yearly holidays: year={year}")
    try:
        require_admin(request)
        result = HolidayService.all(year=year)
        if result.success:
            data = extract_rows(result.data) if result.data else []
            return JSONResponse(jsonable_encoder({"success": True, "data": data, "year": year, "total": len(data)}))
        return JSONResponse({"success": False, "error": result.message}, status_code=400)
    except HTTPException:
        raise
    except Exception as exc:
        log.error(f"Failed to get yearly holidays: {exc}")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)


@router.get("/check", name="portal_joki_admin_holiday_check")
async def holiday_check(request: Request, tanggal: str = Query(..., description="Tanggal (YYYY-MM-DD)")):
    log.info(f"Check holiday: tanggal={tanggal}")
    try:
        require_admin(request)
        try:
            tanggal_date = parse_iso_date(tanggal)
        except ValueError:
            return JSONResponse(
                {"success": False, "error": "Format tanggal tidak valid. Gunakan YYYY-MM-DD."},
                status_code=400,
            )

        result = HolidayService.by_date(tanggal_date)
        return JSONResponse({
            "success": True,
            "is_holiday": bool(result.success and result.data and result.data.get("is_holiday", False)),
            "data": result.data if result.success else None,
        })
    except HTTPException:
        raise
    except Exception as exc:
        log.error(f"Failed to check holiday: {exc}")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)
