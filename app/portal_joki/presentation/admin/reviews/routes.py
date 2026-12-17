from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Query

from app.core.templates import templates
from app.dependencies.auth import require_admin

from app.portal_joki.repositories.reviews.review_repository import (
    ReviewRepository,
)
from app.portal_joki.repositories.assignments.assignment_repository import (
    PenugasanRepository,
)
from app.portal_joki.repositories.uploads.upload_repository import (
    UploadRepository,
)

from app.portal_joki.presentation.admin.reviews.helpers import (
    get_review_status_label,
    get_review_status_color,
)

from app.utils.logger import log


router = APIRouter()


# ============================================================================
# REVIEW LIST
# ============================================================================

@router.get(
    "/",
    name="portal_joki_admin_review",
)
async def review_list(
    request: Request,
    status: Optional[int] = Query(None, description="Filter by status"),
    penugasan_id: Optional[int] = Query(
        None,
        description="Filter by penugasan",
    ),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    """
    Admin review list page.

    Sumber data:
    - Default      : Upload yang belum direview.
    - penugasan_id : Upload belum direview pada penugasan tertentu.
    - status       : Riwayat review berdasarkan status.

    Identitas siklus upload:
    (penugasan_id, nomor).

    Pemisahan halaman:
    - Antrean upload : _pending_list.html
    - Riwayat review : _review_list.html
    """

    log.info(
        "Admin review list: "
        f"page={page}, status={status}, penugasan_id={penugasan_id}"
    )

    try:
        admin = require_admin(request)

        offset = (page - 1) * limit

        # --------------------------------------------------------------------
        # DATA SOURCE
        # Prioritas filter: penugasan_id > status > antrean default.
        # --------------------------------------------------------------------

        if penugasan_id is not None:
            # Antrean upload berdasarkan penugasan.
            is_pending_queue = True

            data = ReviewRepository.get_pending_uploads(
                limit=limit,
                offset=offset,
                penugasan_id=penugasan_id,
            )

            total = ReviewRepository.count_pending_uploads(
                penugasan_id=penugasan_id,
            )

        elif status is not None:
            # Riwayat review berdasarkan status.
            is_pending_queue = False

            data = ReviewRepository.get_by_status(
                status=status,
                limit=limit,
                offset=offset,
            )

            total = ReviewRepository.count(
                status=status,
            )

        else:
            # Seluruh upload yang belum direview.
            is_pending_queue = True

            data = ReviewRepository.get_pending_uploads(
                limit=limit,
                offset=offset,
            )

            total = ReviewRepository.count_pending_uploads()

        # --------------------------------------------------------------------
        # STATUS LABEL
        # --------------------------------------------------------------------

        if is_pending_queue:
            for item in data:
                item["status_label"] = "Menunggu Review"
                item["status_color"] = "secondary"

        else:
            for item in data:
                item["status_label"] = get_review_status_label(
                    item.get("status", 0)
                )

                item["status_color"] = get_review_status_color(
                    item.get("status", 0)
                )

        # --------------------------------------------------------------------
        # PAGINATION
        # --------------------------------------------------------------------

        total_pages = max(
            1,
            (total + limit - 1) // limit,
        )

        # --------------------------------------------------------------------
        # TEMPLATE RESPONSE
        # --------------------------------------------------------------------

        return templates.TemplateResponse(
            "portal_joki/admin/review/index.html",
            {
                "request": request,
                "title": "Daftar Review",
                "admin": admin,

                # Data
                "reviews": data,
                "total": total,

                # Pagination
                "page": page,
                "limit": limit,
                "total_pages": total_pages,

                # Filter
                "status": status,
                "penugasan_id": penugasan_id,

                # Penentu template antrean / riwayat
                "is_pending_queue": is_pending_queue,

                # Helpers
                "get_status_label": get_review_status_label,
                "get_status_color": get_review_status_color,

                "generated_at": datetime.now(),
            },
        )

    except Exception as e:
        log.exception(
            f"Failed to load review list: {e}"
        )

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

                "status": status,
                "penugasan_id": penugasan_id,

                # Default aman ketika terjadi error
                "is_pending_queue": False,

                "generated_at": datetime.now(),
            },
        )


# ============================================================================
# REVIEW DETAIL
# ============================================================================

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

    Detail upload diambil berdasarkan:
    (penugasan_id, nomor).

    Riwayat review tetap dapat dibuka meskipun
    file upload sudah tidak tersedia.
    """

    log.info(
        f"Admin review detail: ID={review_id}"
    )

    admin = None

    try:
        admin = require_admin(request)

        # --------------------------------------------------------------------
        # REVIEW DATA
        # --------------------------------------------------------------------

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

        # --------------------------------------------------------------------
        # ASSIGNMENT DATA
        # --------------------------------------------------------------------

        penugasan = PenugasanRepository.get(
            review.get("penugasan_id")
        )

        # --------------------------------------------------------------------
        # UPLOAD DATA
        # Ambil upload sesuai siklus review, bukan upload terbaru.
        # --------------------------------------------------------------------

        upload = UploadRepository.get_by_cycle(
            penugasan_id=review["penugasan_id"],
            nomor=review["nomor"],
        )

        # --------------------------------------------------------------------
        # REVIEW STATUS
        # --------------------------------------------------------------------

        review["status_label"] = get_review_status_label(
            review.get("status", 0)
        )

        review["status_color"] = get_review_status_color(
            review.get("status", 0)
        )

        # --------------------------------------------------------------------
        # TEMPLATE RESPONSE
        # --------------------------------------------------------------------

        return templates.TemplateResponse(
            "portal_joki/admin/review/detail.html",
            {
                "request": request,
                "title": "Detail Review",
                "admin": admin,

                "review": review,
                "penugasan": penugasan,
                "upload": upload,

                "generated_at": datetime.now(),
            },
        )

    except Exception as e:
        log.exception(
            f"Failed to load review detail: {e}"
        )

        return templates.TemplateResponse(
            "portal_joki/admin/review/detail.html",
            {
                "request": request,
                "title": "Detail Review",
                "error": str(e),
                "admin": admin,
            },
        )
