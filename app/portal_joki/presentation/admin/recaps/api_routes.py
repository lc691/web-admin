"""JSON read API for Android Admin recaps."""
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from app.dependencies.auth import require_admin
from app.portal_joki.modules.recaps.service import RekapService
from app.portal_joki.presentation.admin.recaps.helpers import resolve_tanggal
from app.utils.logger import log

router = APIRouter(tags=["Portal Joki Admin Rekap API"])

def _response(request: Request, tanggal_input: Optional[str], kelompok: str):
    require_admin(request)
    tanggal = resolve_tanggal(tanggal_input)
    try:
        recap = RekapService.get_daily_recap(tanggal, kelompok)
        return JSONResponse(jsonable_encoder({"success": True, **recap}))
    except HTTPException:
        raise
    except Exception:
        log.exception("Failed to load Android Admin recap")
        raise HTTPException(status_code=503, detail="Rekap sementara tidak tersedia.")

@router.get("", name="android_admin_rekap_daily")
async def daily_recap(request: Request, tanggal: Optional[str] = Query(None)):
    return _response(request, tanggal, "joki")

@router.get("/joki", name="android_admin_rekap_joki")
async def recap_by_joki(request: Request, tanggal: Optional[str] = Query(None)):
    return _response(request, tanggal, "joki")

@router.get("/kloter", name="android_admin_rekap_kloter")
async def recap_by_kloter(request: Request, tanggal: Optional[str] = Query(None)):
    return _response(request, tanggal, "kloter")
