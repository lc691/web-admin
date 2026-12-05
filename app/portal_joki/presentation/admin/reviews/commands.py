"""Mutation routes for Admin Review."""

from typing import Optional

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.services.reviews.approve_service import ApproveService
from app.portal_joki.services.reviews.revision_service import RevisiService
from app.portal_joki.services.reviews.comment_service import CommentService
from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.portal_joki.repositories.reviews.review_repository import ReviewRepository
from app.portal_joki.services.notifications.notifications_service import NotificationService
from app.utils.logger import log

router = APIRouter()


@router.post(
    "/{review_id}/approve",
    name="portal_joki_admin_review_approve",
)
async def review_approve(
    request: Request,
    review_id: int,
    komentar: Optional[str] = Form(None),
):
    """
    Approve review.
    """
    log.info(f"Approve review: ID={review_id}")
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        # Get review to get penugasan_id
        review = ReviewRepository.get(review_id)

        if not review:
            return JSONResponse({
                "success": False,
                "error": "Review tidak ditemukan.",
            }, status_code=404)

        penugasan_id = review.get("penugasan_id")

        if not penugasan_id:
            return JSONResponse({
                "success": False,
                "error": "Penugasan tidak ditemukan.",
            }, status_code=404)

        # Approve via service
        result = ApproveService.execute(
            penugasan_id=penugasan_id,
            komentar=komentar or review.get("komentar"),
            reviewed_by=admin.get("username", "admin"),
            skip_upload_check=True,
        )

        if result.success:
            try:
                assignment = PenugasanRepository.get(int(penugasan_id))
                joki_id = assignment.get("joki_id") if assignment else None
                if joki_id:
                    NotificationService.notify_approval(
                        assignment_id=int(penugasan_id),
                        review_id=int(result.review_id or review_id),
                        joki_id=int(joki_id),
                    )
            except Exception:
                log.exception("Gagal menyiapkan notifikasi persetujuan tugas")
            return JSONResponse({
                "success": True,
                "message": result.message,
                "review_id": result.review_id,
            })

        return JSONResponse({
            "success": False,
            "error": result.message,
        }, status_code=400)

    except Exception as e:
        log.error(f"Failed to approve review: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)


@router.post(
    "/{review_id}/reject",
    name="portal_joki_admin_review_reject",
)
async def review_reject(
    request: Request,
    review_id: int,
    komentar: str = Form(...),
):
    """
    Reject review (send revision).
    """
    log.info(f"Reject review: ID={review_id}")
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        if not komentar or not komentar.strip():
            return JSONResponse({
                "success": False,
                "error": "Komentar revisi wajib diisi.",
            }, status_code=400)

        # Get review to get penugasan_id
        review = ReviewRepository.get(review_id)

        if not review:
            return JSONResponse({
                "success": False,
                "error": "Review tidak ditemukan.",
            }, status_code=404)

        penugasan_id = review.get("penugasan_id")

        if not penugasan_id:
            return JSONResponse({
                "success": False,
                "error": "Penugasan tidak ditemukan.",
            }, status_code=404)

        # Send revision via service
        result = RevisiService.execute(
            penugasan_id=penugasan_id,
            komentar=komentar,
            reviewed_by=admin.get("username", "admin"),
            skip_upload_check=True,
        )

        if result.success:
            return JSONResponse({
                "success": True,
                "message": result.message,
                "review_id": result.review_id,
            })

        return JSONResponse({
            "success": False,
            "error": result.message,
        }, status_code=400)

    except Exception as e:
        log.error(f"Failed to reject review: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)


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
