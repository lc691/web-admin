"""AJAX/read-only routes for Admin Review."""

from typing import Optional

from fastapi import APIRouter, Request, Query
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.repositories.reviews.review_repository import ReviewRepository
from app.utils.logger import log

from app.portal_joki.presentation.admin.reviews.helpers import (
    get_review_status_label,
    get_review_status_color,
    enrich_review_status,
)

router = APIRouter()


@router.get(
    "/history/{penugasan_id}",
    name="portal_joki_admin_review_history",
)
async def review_history(
    request: Request,
    penugasan_id: int,
    limit: int = Query(50, ge=1, le=200),
):
    """
    Get review history for a penugasan (AJAX).
    """
    log.info(f"Get review history: penugasan_id={penugasan_id}")

    try:
        require_admin(request)

        data = ReviewRepository.get_history(penugasan_id, limit)

        # Add status labels
        for item in data:
            item["status_label"] = get_review_status_label(item.get("status", 0))
            item["status_color"] = get_review_status_color(item.get("status", 0))

        return JSONResponse({
            "success": True,
            "data": data,
            "total": len(data),
            "penugasan_id": penugasan_id,
        })

    except Exception as e:
        log.error(f"Failed to get review history: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)


@router.get(
    "/stats",
    name="portal_joki_admin_review_stats",
)
async def review_stats(
    request: Request,
    penugasan_id: Optional[int] = Query(None),
):
    """
    Get review statistics (AJAX).
    """
    log.info(f"Get review stats: penugasan_id={penugasan_id}")

    try:
        require_admin(request)

        if penugasan_id:
            # Stats for specific penugasan
            counter = ReviewRepository.get_counter(penugasan_id)
            return JSONResponse({
                "success": True,
                "data": counter,
                "penugasan_id": penugasan_id,
            })

        # Overall stats
        total = ReviewRepository.count()
        approved = ReviewRepository.count(status=1)
        revision = ReviewRepository.count(status=2)
        rejected = ReviewRepository.count(status=3)

        return JSONResponse({
            "success": True,
            "data": {
                "total": total,
                "approved": approved,
                "revision": revision,
                "rejected": rejected,
            },
        })

    except Exception as e:
        log.error(f"Failed to get review stats: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)


@router.get(
    "/pending",
    name="portal_joki_admin_review_pending",
)
async def review_pending(
    request: Request,
    limit: int = Query(50, ge=1, le=200),
):
    """
    Get pending reviews (AJAX).
    """
    log.info(f"Get pending reviews: limit={limit}")

    try:
        require_admin(request)

        data = ReviewRepository.get_pending_reviews(limit)

        for item in data:
            item["status_label"] = get_review_status_label(item.get("status", 0))
            item["status_color"] = get_review_status_color(item.get("status", 0))

        return JSONResponse({
            "success": True,
            "data": data,
            "total": len(data),
            "limit": limit,
        })

    except Exception as e:
        log.error(f"Failed to get pending reviews: {e}")
        return JSONResponse({
            "success": False,
            "error": str(e),
        }, status_code=500)
