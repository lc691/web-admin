"""JSON command API for Android Admin review actions."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.presentation.admin.reviews.commands import _cycle_action
from app.portal_joki.modules.reviews.schemas import ReviewApproveRequest, ReviewCommentRequest
from app.portal_joki.modules.reviews.service import ReviewFeatureService
from app.utils.logger import log


router = APIRouter(tags=["Portal Joki Admin Review API"])


def _cycle_body(komentar: Optional[str], status: int, assignment_status: int):
    if status in (2, 3) and not (komentar and komentar.strip()):
        raise HTTPException(status_code=400, detail="Komentar wajib diisi.")
    return komentar


@router.post(
    "/cycles/{penugasan_id}/{nomor}/approve",
    name="android_admin_review_cycle_approve",
)
async def approve_cycle(
    request: Request,
    penugasan_id: int,
    nomor: int,
    payload: ReviewApproveRequest,
):
    _cycle_body(payload.komentar, 1, 3)
    return _cycle_action(request, penugasan_id, nomor, 1, 3, payload.komentar)


@router.post(
    "/cycles/{penugasan_id}/{nomor}/revision",
    name="android_admin_review_cycle_revision",
)
async def request_revision(
    request: Request,
    penugasan_id: int,
    nomor: int,
    payload: ReviewCommentRequest,
):
    komentar = _cycle_body(payload.komentar, 2, 2)
    return _cycle_action(request, penugasan_id, nomor, 2, 2, komentar)


@router.post(
    "/cycles/{penugasan_id}/{nomor}/reject",
    name="android_admin_review_cycle_reject",
)
async def reject_cycle(
    request: Request,
    penugasan_id: int,
    nomor: int,
    payload: ReviewCommentRequest,
):
    komentar = _cycle_body(payload.komentar, 3, 3)
    return _cycle_action(request, penugasan_id, nomor, 3, 3, komentar)


@router.post("/{review_id}/comment", name="android_admin_review_comment")
async def update_review_comment(
    request: Request,
    review_id: int,
    payload: ReviewCommentRequest,
):
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    komentar = payload.komentar.strip()
    if not komentar:
        raise HTTPException(status_code=400, detail="Komentar tidak boleh kosong.")
    try:
        result = ReviewFeatureService.update_comment(
            review_id=review_id,
            komentar=komentar,
            updated_by=admin.get("username", "admin"),
        )
        if result.success:
            return JSONResponse(jsonable_encoder({
                "success": True,
                "message": result.message,
                "data": result.data,
            }))
        return JSONResponse(
            status_code=400,
            content=jsonable_encoder({"success": False, "error": result.message}),
        )
    except Exception:
        log.exception("Failed to update review comment through Android Admin API")
        raise HTTPException(status_code=500, detail="Komentar review gagal diperbarui.")
