"""Mutation routes untuk review berdasarkan siklus upload."""

from typing import Optional
from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse
from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.reviews.review_transaction_repository import create_review_and_update_status
from app.portal_joki.services.reviews.comment_service import CommentService
from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.portal_joki.services.notifications.notifications_service import NotificationService
from app.utils.logger import log

router = APIRouter()

def _cycle_action(request: Request, penugasan_id: int, nomor: int, status: int,
                  assignment_status: int, komentar: Optional[str] = None):
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    if status in (2, 3) and not (komentar and komentar.strip()):
        return JSONResponse({"success": False, "error": "Komentar wajib diisi."}, status_code=400)
    try:
        review_id, error = create_review_and_update_status(
            penugasan_id=penugasan_id, nomor=nomor, review_status=status,
            assignment_status=assignment_status, komentar=(komentar.strip() if komentar else None),
            reviewed_by=admin.get("username", "admin"),
        )
        if error:
            return JSONResponse({"success": False, "error": error}, status_code=400)
        if status == 1:
            try:
                assignment = PenugasanRepository.get(penugasan_id)
                if assignment and assignment.get("joki_id"):
                    NotificationService.notify_approval(
                        assignment_id=penugasan_id, review_id=review_id,
                        joki_id=int(assignment["joki_id"]),
                    )
            except Exception:
                log.exception("Gagal mengirim notifikasi approval")
        return JSONResponse({"success": True, "message": {1: "Upload berhasil disetujui.", 2: "Revisi berhasil dikirim.", 3: "Upload berhasil ditolak."}[status], "review_id": review_id})
    except Exception as exc:
        log.exception("Gagal memproses review siklus")
        return JSONResponse({"success": False, "error": str(exc)}, status_code=500)

@router.post("/cycles/{penugasan_id}/{nomor}/approve", name="portal_joki_admin_review_cycle_approve")
async def cycle_approve(request: Request, penugasan_id: int, nomor: int, komentar: Optional[str] = Form(None)):
    return _cycle_action(request, penugasan_id, nomor, 1, 3, komentar)

@router.post("/cycles/{penugasan_id}/{nomor}/revision", name="portal_joki_admin_review_cycle_revision")
async def cycle_revision(request: Request, penugasan_id: int, nomor: int, komentar: str = Form(...)):
    return _cycle_action(request, penugasan_id, nomor, 2, 2, komentar)

@router.post("/cycles/{penugasan_id}/{nomor}/reject", name="portal_joki_admin_review_cycle_reject")
async def cycle_reject(request: Request, penugasan_id: int, nomor: int, komentar: str = Form(...)):
    return _cycle_action(request, penugasan_id, nomor, 3, 3, komentar)

@router.post(
    "/{review_id}/comment",
    name="portal_joki_admin_review_comment",
)
async def review_comment(
    request: Request,
    review_id: int,
    komentar: str = Form(...),
):
    """
    Update review comment.
    """
    log.info(f"Update review comment: ID={review_id}")
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        if not komentar or not komentar.strip():
            return JSONResponse({
                "success": False,
                "error": "Komentar tidak boleh kosong.",
            }, status_code=400)

        result = CommentService.execute(
            review_id=review_id,
            komentar=komentar,
            updated_by=admin.get("username", "admin"),
        )

        if result.success:
            return JSONResponse({
                "success": True,
                "message": result.message,
                "data": result.data,
            })

        return JSONResponse({
            "success": False,
            "error": result.message,
        }, status_code=400)

    except Exception as e:
        log.error(f"Failed to update comment: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)
