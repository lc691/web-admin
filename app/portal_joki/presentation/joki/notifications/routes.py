"""Authenticated notification inbox for Joki users."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import get_current_joki
from app.portal_joki.repositories.notifications.notifications_repository import NotificationRepository
from app.portal_joki.services.notifications.notifications_service import NotificationService
from app.utils.logger import log

router = APIRouter(tags=["Portal Joki Notifications"])


@router.get("/notifications", name="portal_joki_notifications_list")
async def notifications_list(user: dict = Depends(get_current_joki)):
    try:
        return JSONResponse(jsonable_encoder({"success": True, **NotificationService.inbox("joki", int(user["id"]))}))
    except Exception:
        log.exception("Gagal memuat notifikasi Joki")
        raise HTTPException(status_code=503, detail="Notifikasi sementara tidak tersedia.")


@router.post("/notifications/{notification_id}/read", name="portal_joki_notifications_mark_read")
async def notifications_mark_read(
    notification_id: int,
    request: Request,
    user: dict = Depends(get_current_joki),
):
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        updated = NotificationRepository.mark_read(notification_id, "joki", int(user["id"]))
        if not updated:
            raise HTTPException(status_code=404, detail="Notifikasi tidak ditemukan.")
        return {"success": True}
    except HTTPException:
        raise
    except Exception:
        log.exception("Gagal menandai notifikasi Joki")
        raise HTTPException(status_code=503, detail="Notifikasi sementara tidak tersedia.")
