from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse

from app.portal_joki.presentation.admin.master_kloter.dependencies import KloterRepository, templates, logger

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    keyword: Optional[str] = "",
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
):
    try:
        result = KloterRepository.get_all_paginated(
            keyword=keyword if keyword else None,
            page=page,
            per_page=per_page,
        )
        data = result["data"]
        total = result["total"]
        total_pages = result["total_pages"]
        stats = KloterRepository.get_statistics()
    except Exception as exc:
        logger.exception("Error fetching kloter data")
        raise HTTPException(
            status_code=500,
            detail=f"Gagal mengambil data kloter: {str(exc)}",
        ) from exc

    return templates.TemplateResponse(
        "portal_joki/admin/master_kloter/index.html",
        {
            "request": request,
            "title": "Master Kloter",
            "data": data,
            "stats": stats,
            "keyword": keyword,
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": total_pages,
        },
    )


@router.get("/add", response_class=HTMLResponse)
def add_form(request: Request):
    return templates.TemplateResponse(
        "portal_joki/admin/master_kloter/form.html",
        {
            "request": request,
            "title": "Tambah Kloter",
            "mode": "add",
            "item": None,
        },
    )


@router.get("/edit/{kloter_id}", response_class=HTMLResponse)
def edit_form(request: Request, kloter_id: int):
    try:
        item = KloterRepository.get_by_id(kloter_id)
        if not item:
            raise HTTPException(
                status_code=404,
                detail=f"Data kloter dengan ID {kloter_id} tidak ditemukan.",
            )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error fetching kloter by ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail=f"Gagal mengambil data kloter: {str(exc)}",
        ) from exc

    return templates.TemplateResponse(
        "portal_joki/admin/master_kloter/form.html",
        {
            "request": request,
            "title": "Edit Kloter",
            "mode": "edit",
            "item": item,
        },
    )
