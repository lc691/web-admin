"""Create, update, delete, and bulk-delete holiday routes."""

from typing import Optional

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.holidays.service import (
    HolidayFeatureService as HolidayService,
)
from app.utils.logger import log

from app.portal_joki.presentation.admin.holidays.helpers import parse_iso_date


router = APIRouter()


def _error(message: str, status_code: int = 400):
    return JSONResponse({"success": False, "error": message}, status_code=status_code)


@router.post("/create", name="portal_joki_admin_holiday_create")
async def holiday_create(
    request: Request,
    tanggal: str = Form(...),
    nama: str = Form(...),
    keterangan: Optional[str] = Form(None),
):
    log.info(f"Create holiday: tanggal={tanggal}, nama={nama}")
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        try:
            tanggal_date = parse_iso_date(tanggal)
        except ValueError:
            return _error("Format tanggal tidak valid. Gunakan YYYY-MM-DD.")

        if not nama or not nama.strip():
            return _error("Nama hari libur wajib diisi.")

        result = HolidayService.create(
            tanggal=tanggal_date,
            nama=nama.strip(),
            keterangan=keterangan.strip() if keterangan else None,
        )
        if result.success:
            log.info(f"Holiday created: {result.data}")
            return JSONResponse({"success": True, "message": result.message, "data": result.data})
        return _error(result.message)
    except Exception as exc:
        log.error(f"Failed to create holiday: {exc}")
        return _error(str(exc), 500)


@router.post("/update", name="portal_joki_admin_holiday_update")
async def holiday_update(
    request: Request,
    holiday_id: int = Form(...),
    tanggal: str = Form(...),
    nama: str = Form(...),
    keterangan: Optional[str] = Form(None),
):
    log.info(f"Update holiday: ID={holiday_id}, tanggal={tanggal}, nama={nama}")
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        try:
            tanggal_date = parse_iso_date(tanggal)
        except ValueError:
            return _error("Format tanggal tidak valid. Gunakan YYYY-MM-DD.")

        if not nama or not nama.strip():
            return _error("Nama hari libur wajib diisi.")

        result = HolidayService.update(
            holiday_id=holiday_id,
            tanggal=tanggal_date,
            nama=nama.strip(),
            keterangan=keterangan.strip() if keterangan else None,
        )
        if result.success:
            log.info(f"Holiday updated: ID={holiday_id}")
            return JSONResponse({"success": True, "message": result.message, "data": result.data})
        return _error(result.message)
    except Exception as exc:
        log.error(f"Failed to update holiday: {exc}")
        return _error(str(exc), 500)


@router.post("/delete", name="portal_joki_admin_holiday_delete")
async def holiday_delete(request: Request, holiday_id: int = Form(...)):
    log.info(f"Delete holiday: ID={holiday_id}")
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        result = HolidayService.delete(holiday_id)
        if result.success:
            log.info(f"Holiday deleted: ID={holiday_id}")
            return JSONResponse({"success": True, "message": result.message, "data": result.data})
        return _error(result.message)
    except Exception as exc:
        log.error(f"Failed to delete holiday: {exc}")
        return _error(str(exc), 500)


@router.post("/bulk-delete", name="portal_joki_admin_holiday_bulk_delete")
async def holiday_bulk_delete(request: Request, holiday_ids: str = Form(...)):
    log.info(f"Bulk delete holidays: {holiday_ids}")
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        try:
            ids = [int(value.strip()) for value in holiday_ids.split(",") if value.strip()]
        except ValueError:
            return _error("Daftar ID hari libur tidak valid.")

        if not ids:
            return _error("Tidak ada ID yang dipilih.")

        result = HolidayService.delete_bulk(ids)
        if result.success:
            log.info(f"Holidays bulk deleted: {len(ids)} items")
            return JSONResponse({"success": True, "message": result.message, "data": result.data})
        return JSONResponse(
            {"success": False, "error": result.message, "errors": result.errors},
            status_code=400,
        )
    except Exception as exc:
        log.error(f"Failed to bulk delete holidays: {exc}")
        return _error(str(exc), 500)
