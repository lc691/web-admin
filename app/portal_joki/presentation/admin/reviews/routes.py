"""HTML page routes for Admin Review."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Query

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.reviews.review_repository import ReviewRepository
from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.utils.logger import log

from app.portal_joki.presentation.admin.reviews.helpers import (
    get_review_status_label,
    get_review_status_color,
    enrich_review_status,
)

router = APIRouter()


@router.get(
    "/",
    name="portal_joki_admin_review",
)
async def review_list(
    request: Request,
    status: Optional[int] = Query(None, description="Filter by status"),
    penugasan_id: Optional[int] = Query(None, description="Filter by penugasan"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    """
    Admin review list page.
    """
    log.info(f"Admin review list: page={page}, status={status}, penugasan_id={penugasan_id}")

    try:
        admin = require_admin(request)

        offset = (page - 1) * limit

        # Get reviews
        if penugasan_id:
            data = ReviewRepository.get_history(penugasan_id, limit)
            total = len(data)
        elif status is not None:
            data = ReviewRepository.get_by_status(
                status=status,
                limit=limit,
                offset=offset,
            )
            total = ReviewRepository.count(status=status)
        else:
            # Get all reviews - use get_all if available, or get by status with all statuses
            data = ReviewRepository.get_by_status(
                status=1,  # Default to approved
                limit=limit,
                offset=offset,
            )
            total = ReviewRepository.count()

        # Add status labels
        for item in data:
            item["status_label"] = get_review_status_label(item.get("status", 0))
            item["status_color"] = get_review_status_color(item.get("status", 0))

        # Calculate pagination
        total_pages = (total + limit - 1) // limit if total > 0 else 1

        return templates.TemplateResponse(
            "portal_joki/admin/review/index.html",
            {
                "request": request,
                "title": "Daftar Review",
                "admin": admin,
                "reviews": data,
                "total": total,
                "page": page,
                "limit": limit,
                "total_pages": total_pages,
                "status": status,
                "penugasan_id": penugasan_id,
                "get_status_label": get_review_status_label,
                "get_status_color": get_review_status_color,
                "generated_at": datetime.now(),
            },
        )

    except Exception as e:
        log.error(f"Failed to load review list: {e}")
        return templates.TemplateResponse(
            "portal_joki/admin/review/index.html",
            {
                "request": request,
                "title": "Daftar Review",
                "error": str(e),
                "reviews": [],
                "total": 0,
                "page": 1,
                "limit": 20,
                "total_pages": 1,
                "generated_at": datetime.now(),
            },
        )


@router.get(
    "/{review_id}",
    name="portal_joki_admin_review_detail",
)
async def review_detail(
    request: Request,
    review_id: int,
):
    """
    Admin review detail page.
    """
    log.info(f"Admin review detail: ID={review_id}")

    admin = None
    try:
        admin = require_admin(request)

        review = ReviewRepository.get(review_id)

        if not review:
            return templates.TemplateResponse(
                "portal_joki/admin/review/detail.html",
                {
                    "request": request,
                    "title": "Detail Review",
                    "error": "Review tidak ditemukan.",
                    "admin": admin,
                },
            )

        # Get penugasan detail
        penugasan = PenugasanRepository.get(review.get("penugasan_id"))

        review["status_label"] = get_review_status_label(review.get("status", 0))
        review["status_color"] = get_review_status_color(review.get("status", 0))

        return templates.TemplateResponse(
            "portal_joki/admin/review/detail.html",
            {
                "request": request,
                "title": "Detail Review",
                "admin": admin,
                "review": review,
                "penugasan": penugasan,
                "generated_at": datetime.now(),
            },
        )

    except Exception as e:
        log.error(f"Failed to load review detail: {e}")
        return templates.TemplateResponse(
            "portal_joki/admin/review/detail.html",
            {
                "request": request,
                "title": "Detail Review",
                "error": str(e),
                "admin": admin,
            },
        )
