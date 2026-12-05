"""Authenticated notification inbox for Portal Joki administrators."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.notifications.notifications_repository import NotificationRepository
from app.portal_joki.services.notifications.notifications_service import NotificationService
from app.utils.logger import log

router = APIRouter(tags=["Portal Joki Admin Notifications"])


def _admin_id(admin: dict) -> int:
    user_id = admin.get("user_id") or admin.get("id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Identitas admin tidak valid.")
    return int(user_id)


@router.get("/notifications", name="portal_joki_admin_notifications_list")
async def notifications_list(request: Request):
    admin = require_admin(request)
    try:
        return JSONResponse(jsonable_encoder({"success": True, **NotificationService.inbox("admin", _admin_id(admin))}))
    except HTTPException:
        raise
    except Exception:
        log.exception("Gagal memuat notifikasi Admin Portal Joki")
        raise HTTPException(status_code=503, detail="Notifikasi sementara tidak tersedia.")


@router.post("/notifications/{notification_id}/read", name="portal_joki_admin_notifications_mark_read")
async def notifications_mark_read(notification_id: int, request: Request):
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    try:
        updated = NotificationRepository.mark_read(notification_id, "admin", _admin_id(admin))
        if not updated:
            raise HTTPException(status_code=404, detail="Notifikasi tidak ditemukan.")
        return {"success": True}
    except HTTPException:
        raise
    except Exception:
        log.exception("Gagal menandai notifikasi Admin Portal Joki")
        raise HTTPException(status_code=503, detail="Notifikasi sementara tidak tersedia.")
