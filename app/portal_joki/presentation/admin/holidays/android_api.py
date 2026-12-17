"""JSON command API for Android Admin holidays."""

from datetime import date

from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.holidays.schemas import (
    BulkHolidayDeleteRequest,
    HolidayIdRequest,
    HolidayUpdateRequest,
    HolidayWriteRequest,
)
from app.portal_joki.modules.holidays.service import (
    HolidayFeatureService as HolidayService,
)
from app.portal_joki.presentation.admin.holidays.helpers import parse_iso_date
from app.utils.logger import log

router = APIRouter(tags=["Portal Joki Admin Holiday API"])



def _mutation_access(request: Request) -> None:
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))


def _parse_date(value: str) -> date:
    try:
        return parse_iso_date(value)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Format tanggal tidak valid. Gunakan YYYY-MM-DD.",
        )


def _service_response(result, status_code: int = 200):
    return JSONResponse(
        status_code=status_code if result.success else 400,
        content=jsonable_encoder({
            "success": result.success,
            "message": result.message,
            "data": result.data,
            "errors": result.errors,
        }),
    )


@router.post("/create", status_code=201, name="android_admin_holiday_create")
async def create_holiday(request: Request, payload: HolidayWriteRequest):
    _mutation_access(request)
    tanggal = _parse_date(payload.tanggal)
    nama = payload.nama.strip()
    if not nama:
        raise HTTPException(status_code=400, detail="Nama hari libur wajib diisi.")
    try:
        result = HolidayService.create(
            tanggal=tanggal,
            nama=nama,
            keterangan=payload.keterangan.strip() if payload.keterangan else None,
        )
        return _service_response(result, status_code=201)
    except HTTPException:
        raise
    except Exception:
        log.exception("Failed to create holiday through Android Admin API")
        raise HTTPException(status_code=500, detail="Hari libur gagal dibuat.")


@router.post("/update", name="android_admin_holiday_update")
async def update_holiday(request: Request, payload: HolidayUpdateRequest):
    _mutation_access(request)
    tanggal = _parse_date(payload.tanggal)
    nama = payload.nama.strip()
    if not nama:
        raise HTTPException(status_code=400, detail="Nama hari libur wajib diisi.")
    try:
        result = HolidayService.update(
            holiday_id=payload.holiday_id,
            tanggal=tanggal,
            nama=nama,
            keterangan=payload.keterangan.strip() if payload.keterangan else None,
        )
        return _service_response(result)
    except HTTPException:
        raise
    except Exception:
        log.exception("Failed to update holiday through Android Admin API")
        raise HTTPException(status_code=500, detail="Hari libur gagal diperbarui.")


@router.post("/delete", name="android_admin_holiday_delete")
async def delete_holiday(request: Request, payload: HolidayIdRequest):
    _mutation_access(request)
    try:
        result = HolidayService.delete(payload.holiday_id)
        return _service_response(result)
    except Exception:
        log.exception("Failed to delete holiday through Android Admin API")
        raise HTTPException(status_code=500, detail="Hari libur gagal dihapus.")


@router.post("/bulk-delete", name="android_admin_holiday_bulk_delete")
async def bulk_delete_holidays(
    request: Request,
    payload: BulkHolidayDeleteRequest,
):
    _mutation_access(request)
    ids = list(dict.fromkeys(payload.holiday_ids))
    if any(holiday_id <= 0 for holiday_id in ids):
        raise HTTPException(status_code=400, detail="Daftar ID hari libur tidak valid.")
    try:
        result = HolidayService.delete_bulk(ids)
        return _service_response(result)
    except Exception:
        log.exception("Failed to bulk delete holidays through Android Admin API")
        raise HTTPException(status_code=500, detail="Hari libur gagal dihapus.");
