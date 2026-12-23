"""Halaman riwayat aktivitas Joki."""

from typing import Any

from fastapi import APIRouter, Depends, Query, Request

from app.core.templates import templates
from app.dependencies.auth import get_current_joki
from app.portal_joki.repositories.reviews.joki_history_repository import (
    JokiHistoryRepository,
)
from app.portal_joki.repositories.uploads.upload_repository import UploadRepository


router = APIRouter(
    prefix="/riwayat",
    tags=["Portal Joki Riwayat"],
)

PAGE_SIZE = 20

UPLOAD_TEMPLATE = "portal_joki/joki/riwayat/upload/index.html"
REVISION_TEMPLATE = "portal_joki/joki/riwayat/revisi/index.html"
COMPLETED_TEMPLATE = "portal_joki/joki/riwayat/selesai/index.html"


def _render_history(
    request: Request,
    user: dict,
    title: str,
    active_page: str,
    items: list,
    page: int,
    total: int,
    template: str,
    extra_context: dict[str, Any] | None = None,
):
    """Menyusun context dan menampilkan halaman riwayat."""

    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)

    context = {
        "request": request,
        "title": title,
        "active_page": active_page,
        "user": user,
        "items": items,
        "page": page,
        "total": total,
        "total_pages": total_pages,
        "has_previous": page > 1,
        "has_next": page < total_pages,
    }

    if extra_context:
        context.update(extra_context)

    return templates.TemplateResponse(template, context)



@router.get("/upload", name="portal_joki_history_upload")
async def history_upload(
    request: Request,
    page: int = Query(1, ge=1),
    user=Depends(get_current_joki),
):
    """Menampilkan riwayat upload Joki."""

    joki_id = int(user["id"])
    offset = (page - 1) * PAGE_SIZE

    items = UploadRepository.get_by_joki(
        joki_id=joki_id,
        limit=PAGE_SIZE,
        offset=offset,
    )

    # Konversi RealDictRow menjadi dict.
    items = [dict(item) for item in items]

    total = UploadRepository.count_by_joki(joki_id)
    stats = UploadRepository.get_history_stats_by_joki(joki_id)

    for item in items:
        item["file_url"] = (
            f"/portal-joki/penugasan/{item['penugasan_id']}"
            f"/upload/{item['id']}/file"
        )

    return _render_history(
        request=request,
        user=user,
        title="Riwayat Upload",
        active_page="history_upload",
        items=items,
        page=page,
        total=total,
        template=UPLOAD_TEMPLATE,
        extra_context={"stats": stats},
    )


@router.get("/revisi", name="portal_joki_history_revision")
async def history_revision(
    request: Request,
    page: int = Query(1, ge=1),
    user=Depends(get_current_joki),
):
    """Menampilkan riwayat pekerjaan yang perlu direvisi."""

    joki_id = int(user["id"])
    offset = (page - 1) * PAGE_SIZE

    items = JokiHistoryRepository.get_reviews(
        joki_id=joki_id,
        status=2,
        limit=PAGE_SIZE,
        offset=offset,
    )

    total = JokiHistoryRepository.count_reviews(
        joki_id=joki_id,
        status=2,
    )

    return _render_history(
        request=request,
        user=user,
        title="Riwayat Revisi",
        active_page="history_revision",
        items=items,
        page=page,
        total=total,
        template=REVISION_TEMPLATE,
    )


@router.get("/selesai", name="portal_joki_history_completed")
async def history_completed(
    request: Request,
    page: int = Query(1, ge=1),
    user=Depends(get_current_joki),
):
    """Menampilkan riwayat pekerjaan yang telah selesai."""

    joki_id = int(user["id"])
    offset = (page - 1) * PAGE_SIZE

    items = JokiHistoryRepository.get_completed(
        joki_id=joki_id,
        limit=PAGE_SIZE,
        offset=offset,
    )

    total = JokiHistoryRepository.count_completed(joki_id)

    return _render_history(
        request=request,
        user=user,
        title="Riwayat Penyelesaian",
        active_page="history_completed",
        items=items,
        page=page,
        total=total,
        template=COMPLETED_TEMPLATE,
    )
