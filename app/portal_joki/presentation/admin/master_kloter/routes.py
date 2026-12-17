from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import HTMLResponse

from app.core.templates import templates
from app.portal_joki.modules.master_kloter.service import KloterError, KloterService
from app.utils.logger import log


router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    keyword: Optional[str] = "",
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
):
    try:
        result = KloterService.list_paginated(
            keyword=keyword if keyword else None,
            page=page,
            per_page=per_page,
        )
        stats = KloterService.statistics()
    except Exception as exc:
        log.exception("Error fetching Kloter data")
        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil data Kloter.",
        ) from exc

    return templates.TemplateResponse(
        "portal_joki/admin/master_kloter/index.html",
        {
            "request": request,
            "title": "Master Kloter",
            "data": result["data"],
            "stats": stats,
            "keyword": keyword,
            "page": page,
            "per_page": per_page,
            "total": result["total"],
            "total_pages": result["total_pages"],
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
        item = KloterService.get(kloter_id)
    except KloterError as error:
        if error.code == "not_found":
            raise HTTPException(status_code=404, detail=error.message)
        raise HTTPException(status_code=500, detail=error.message)
    except Exception as exc:
        log.exception("Error fetching Kloter ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail="Gagal mengambil data Kloter.",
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
