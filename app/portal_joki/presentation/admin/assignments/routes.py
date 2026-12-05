"""Halaman daftar, tambah, detail, dan edit penugasan."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query, Request
from fastapi.responses import RedirectResponse, JSONResponse

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.repositories.assignments.kloter_repository import KloterRepository
from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.portal_joki.services.assignments.detail_service import DetailService
from app.portal_joki.services.assignments.list_service import ListService
from app.utils.logger import log

from app.portal_joki.presentation.admin.assignments.helpers import get_status_color, get_status_label, parse_date, redirect_with_message

router = APIRouter()


@router.get("/", name="portal_joki_admin_penugasan")
async def penugasan_list(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[int] = Query(None, ge=0, le=3),
    joki_id: Optional[int] = Query(None, gt=0),
    kloter_id: Optional[int] = Query(None, gt=0),
    tanggal: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
):
    """Menampilkan daftar penugasan dengan filter tanggal, status, dan joki."""
    log.info(
        "Admin penugasan list: page=%s, limit=%s, status=%s",
        page, limit, status,
    )

    try:
        admin = require_admin(request)
        selected_date = parse_date(tanggal)
        result = ListService.all(
            limit=limit,
            offset=(page - 1) * limit,
            status=status,
            joki_id=joki_id,
            kloter_id=kloter_id,
            start_date=selected_date,
            end_date=selected_date,
            search=search,
        )
        if not result.success:
            raise RuntimeError(result.message)

        joki_list = AuthRepository.get_active()
        kloter_list = KloterRepository.get_active()
        total = result.total
        total_pages = max(1, (total + limit - 1) // limit)

        return templates.TemplateResponse(
            "portal_joki/admin/penugasan/list/index.html",
            {
                "request": request,
                "title": "Daftar Penugasan",
                "admin": admin,
                "penugasan": result.data,
                "total": total,
                "page": page,
                "limit": limit,
                "total_pages": total_pages,
                "status": status,
                "joki_id": joki_id,
                "kloter_id": kloter_id,
                "tanggal": tanggal,
                "joki_list": joki_list,
                "kloter_list": kloter_list,
                "search": search,
                "get_status_label": get_status_label,
                "get_status_color": get_status_color,
                "generated_at": datetime.now(),
            },
        )
    except ValueError:
        return redirect_with_message(
            "/admin/portal-joki/penugasan", "error", "Format tanggal harus YYYY-MM-DD."
        )
    except Exception:
        log.exception("Failed to load penugasan list")
        return templates.TemplateResponse(
            "portal_joki/admin/penugasan/list/index.html",
            {
                "request": request,
                "title": "Daftar Penugasan",
                "error": "Daftar penugasan gagal dimuat. Silakan coba kembali.",
                "penugasan": [],
                "total": 0,
                "page": page,
                "limit": limit,
                "total_pages": 1,
                "status": status,
                "joki_id": joki_id,
                "kloter_id": kloter_id,
                "tanggal": tanggal,
                "joki_list": [],
                "kloter_list": [],
                "search": search,
                "get_status_label": get_status_label,
                "get_status_color": get_status_color,
                "generated_at": datetime.now(),
            },
        )


@router.get("/create", name="portal_joki_admin_penugasan_create")
async def penugasan_create_page(request: Request):
    """Menampilkan form penugasan baru."""
    try:
        admin = require_admin(request)
        return templates.TemplateResponse(
            "portal_joki/admin/penugasan/form/index.html",
            {
                "request": request,
                "title": "Tambah Penugasan",
                "admin": admin,
                "mode": "create",
                "today": datetime.now().date().isoformat(),
                "joki_list": AuthRepository.get_active(),
                "kloter_list": KloterRepository.get_active(),
                "generated_at": datetime.now(),
            },
        )
    except Exception:
        log.exception("Failed to load create penugasan page")
        return redirect_with_message(
            "/admin/portal-joki/penugasan", "error", "Form penugasan gagal dimuat."
        )


@router.get("/next-absen", name="portal_joki_admin_penugasan_next_absen")
async def penugasan_next_absen(request: Request, joki_id: int, tanggal: str):
    """API untuk mengisi pasangan absen berikutnya sesuai max_absen Joki."""
    try:
        require_admin(request)
        selected_date = parse_date(tanggal)
        joki = next((item for item in AuthRepository.get_active() if int(item["id"]) == joki_id), None)
        if not joki:
            return JSONResponse({"success": False, "message": "Joki tidak ditemukan atau tidak aktif."}, status_code=404)
        max_absen = int(joki.get("max_absen") or 4)
        result = PenugasanRepository.get_next_absen(selected_date, joki_id, max_absen)
        return JSONResponse({"success": True, **result})
    except ValueError:
        return JSONResponse({"success": False, "message": "Format tanggal tidak valid."}, status_code=422)
    except Exception:
        log.exception("Failed to calculate next absen")
        return JSONResponse({"success": False, "message": "Gagal menghitung nomor absen."}, status_code=500)


@router.get("/{penugasan_id}/edit", name="portal_joki_admin_penugasan_edit")
async def penugasan_edit_page(request: Request, penugasan_id: int):
    """Menampilkan form edit penugasan."""
    try:
        admin = require_admin(request)
        result = DetailService.execute(
            penugasan_id=penugasan_id,
            include_related=False,
        )

        if not result.success:
            return redirect_with_message(
                "/admin/portal-joki/penugasan", "error", result.message
            )

        return templates.TemplateResponse(
            "portal_joki/admin/penugasan/form/index.html",
            {
                "request": request,
                "title": "Edit Penugasan",
                "admin": admin,
                "mode": "edit",
                "penugasan": result.data,
                "joki_list": AuthRepository.get_active(),
                "kloter_list": KloterRepository.get_active(),
                "generated_at": datetime.now(),
            },
        )
    except Exception:
        log.exception("Failed to load edit penugasan page: ID=%s", penugasan_id)
        return redirect_with_message(
            f"/admin/portal-joki/penugasan/{penugasan_id}/edit",
            "error",
            "Data penugasan gagal dimuat.",
        )


@router.get("/{penugasan_id}", name="portal_joki_admin_penugasan_detail")
async def penugasan_detail(request: Request, penugasan_id: int):
    """Menampilkan detail penugasan beserta data terkait."""
    admin = None
    context = {
        "request": request,
        "title": "Detail Penugasan",
        "penugasan": None,
        "related": {},
        "get_status_label": get_status_label,
        "get_status_color": get_status_color,
        "generated_at": datetime.now(),
    }

    try:
        admin = require_admin(request)
        result = DetailService.execute(
            penugasan_id=penugasan_id,
            include_related=True,
        )
        context["admin"] = admin

        if not result.success:
            context["error"] = result.message
        else:
            context["penugasan"] = result.data
            context["related"] = result.related

    except Exception:
        log.exception("Failed to load penugasan detail: ID=%s", penugasan_id)
        context["admin"] = admin
        context["error"] = "Detail penugasan gagal dimuat."

    return templates.TemplateResponse(
        "portal_joki/admin/penugasan/detail/index.html",
        context,
    )
