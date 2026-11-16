from typing import Optional

from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse
from app.templates import templates
from app.dependencies.auth import require_admin

from app.portal_joki.repositories.auth.auth_repo import (
    PortalJokiAuthRepository,
)
from app.portal_joki.services.auth.password import (
    PortalJokiPasswordService,
)
from app.utils.logger import log


router = APIRouter(
    prefix="/joki",
    tags=["Portal Joki Admin"],
)


@router.get("/", name="portal_joki_admin_joki")
async def master_joki_list(
    request: Request,
    q: Optional[str] = Query(None),
    status: str = Query("all"),
    page: int = Query(1, ge=1),
):
    admin = require_admin(request)

    limit = 20
    offset = (page - 1) * limit

    active_only = status == "active"

    try:
        joki_list = PortalJokiAuthRepository.get_all(
            limit=limit,
            offset=offset,
            active_only=active_only,
            order_by="id",
            order_dir="DESC",
        )

        # Filter pencarian dilakukan di Python agar tidak mengubah repository.
        if q:
            keyword = q.lower().strip()
            joki_list = [
                j for j in joki_list
                if keyword in str(j.get("nama", "")).lower()
                or keyword in str(j.get("kode", "")).lower()
                or keyword in str(j.get("no_hp", "")).lower()
            ]

        return templates.TemplateResponse(
            "portal_joki/admin/master_joki.html",
            {
                "request": request,
                "admin": admin,
                "title": "Master Joki",
                "joki_list": joki_list,
                "q": q or "",
                "status": status,
                "page": page,
            },
        )

    except Exception as e:
        log.exception(f"Gagal memuat Master Joki: {e}")
        return templates.TemplateResponse(
            "portal_joki/admin/master_joki.html",
            {
                "request": request,
                "admin": admin,
                "title": "Master Joki",
                "joki_list": [],
                "q": q or "",
                "status": status,
                "page": page,
                "error": "Gagal memuat data joki.",
            },
        )


@router.post("/create", name="portal_joki_admin_joki_create")
async def create_joki(
    request: Request,
    kode: str = Form(...),
    nama: str = Form(...),
    password: str = Form(...),
    no_hp: Optional[str] = Form(None),
    keterangan: Optional[str] = Form(None),
    harga_per_judul: float = Form(180),
    max_absen: int = Form(4),
):
    require_admin(request)

    try:
        kode = kode.strip()
        nama = nama.strip()

        validation = PortalJokiPasswordService.validate(password)
        if not validation["valid"]:
            return RedirectResponse(
                "/admin/portal-joki/joki?error=password",
                status_code=303,
            )

        password_hash = PortalJokiPasswordService.hash(password)

        joki_id = PortalJokiAuthRepository.create({
            "kode": kode,
            "nama": nama,
            "password_hash": password_hash,
            "no_hp": no_hp,
            "keterangan": keterangan,
            "aktif": True,
            "harga_per_judul": harga_per_judul,
            "max_absen": max_absen,
        })

        if not joki_id:
            return RedirectResponse(
                "/admin/portal-joki/joki?error=create",
                status_code=303,
            )

        return RedirectResponse(
            "/admin/portal-joki/joki?success=created",
            status_code=303,
        )

    except Exception as e:
        log.exception(f"Gagal membuat joki: {e}")
        return RedirectResponse(
            "/admin/portal-joki/joki?error=create",
            status_code=303,
        )


@router.post("/{joki_id}/update", name="portal_joki_admin_joki_update")
async def update_joki(
    request: Request,
    joki_id: int,
    kode: str = Form(...),
    nama: str = Form(...),
    no_hp: Optional[str] = Form(None),
    keterangan: Optional[str] = Form(None),
    harga_per_judul: float = Form(180),
    max_absen: int = Form(4),
    aktif: bool = Form(False),
):
    require_admin(request)

    try:
        kode = kode.strip().upper()
        if not kode:
            return RedirectResponse(
                "/admin/portal-joki/joki?error=invalid_data",
                status_code=303,
            )

        data = {
            "kode": kode,
            "nama": nama.strip(),
            "no_hp": no_hp,
            "keterangan": keterangan,
            "harga_per_judul": harga_per_judul,
            "max_absen": max_absen,
            "aktif": aktif,
        }

        success = PortalJokiAuthRepository.update_profile(
            joki_id,
            data,
        )

        return RedirectResponse(
            "/admin/portal-joki/joki?success=updated" if success
            else "/admin/portal-joki/joki?error=update_failed",
            status_code=303,
        )

    except Exception as e:
        log.exception(f"Gagal mengubah joki {joki_id}: {e}")
        return RedirectResponse(
            "/admin/portal-joki/joki?error=update",
            status_code=303,
        )


@router.post("/{joki_id}/reset-password", name="portal_joki_admin_joki_reset_password")
async def reset_joki_password(
    request: Request,
    joki_id: int,
    new_password: Optional[str] = Form(None),
):
    require_admin(request)

    try:
        result = PortalJokiPasswordService.reset(
            joki_id,
            new_password.strip() if new_password else None,
        )

        if result.get("success"):
            # Jangan pernah mengirim password melalui URL/query string.
            # URL dapat tersimpan di browser history, access log, dan referrer.
            return RedirectResponse(
                "/admin/portal-joki/joki?success=password_reset",
                status_code=303,
            )

        return RedirectResponse(
            "/admin/portal-joki/joki?error=password_reset",
            status_code=303,
        )

    except Exception as e:
        log.exception(f"Gagal reset password joki {joki_id}: {e}")
        return RedirectResponse(
            "/admin/portal-joki/joki?error=password_reset",
            status_code=303,
        )


@router.post("/{joki_id}/deactivate", name="portal_joki_admin_joki_deactivate")
async def deactivate_joki(request: Request, joki_id: int):
    require_admin(request)

    try:
        success = PortalJokiAuthRepository.delete(joki_id, hard_delete=False)
        code = "deactivated" if success else "deactivate_failed"
        return RedirectResponse(
            f"/admin/portal-joki/joki?{'success' if success else 'error'}={code}",
            status_code=303,
        )
    except Exception as e:
        log.exception(f"Gagal menonaktifkan joki {joki_id}: {e}")
        return RedirectResponse(
            "/admin/portal-joki/joki?error=deactivate_failed",
            status_code=303,
        )


@router.post("/{joki_id}/restore", name="portal_joki_admin_joki_restore")
async def restore_joki(request: Request, joki_id: int):
    require_admin(request)

    try:
        success = PortalJokiAuthRepository.restore(joki_id)
        code = "restored" if success else "restore_failed"
        return RedirectResponse(
            f"/admin/portal-joki/joki?{'success' if success else 'error'}={code}",
            status_code=303,
        )
    except Exception as e:
        log.exception(f"Gagal mengaktifkan kembali joki {joki_id}: {e}")
        return RedirectResponse(
            "/admin/portal-joki/joki?error=restore_failed",
            status_code=303,
        )
