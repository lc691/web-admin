from typing import Optional

from fastapi import APIRouter, Request, Query

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.utils.logger import log

router = APIRouter()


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

    context = {
        "request": request,
        "admin": admin,
        "title": "Master Joki",
        "joki_list": [],
        "q": q or "",
        "status": status,
        "page": page,
    }

    try:
        joki_list = AuthRepository.get_all(
            limit=limit,
            offset=offset,
            active_only=active_only,
            order_by="id",
            order_dir="DESC",
        )

        # Pertahankan perilaku pencarian yang sebelumnya dilakukan di Python.
        if q:
            keyword = q.lower().strip()
            joki_list = [
                j for j in joki_list
                if keyword in str(j.get("nama", "")).lower()
                or keyword in str(j.get("kode", "")).lower()
                or keyword in str(j.get("no_hp", "")).lower()
            ]

        context["joki_list"] = joki_list

    except Exception as e:
        log.exception(f"Gagal memuat Master Joki: {e}")
        context["error"] = "Gagal memuat data joki."

    return templates.TemplateResponse(
        "portal_joki/admin/master_joki/index.html",
        context,
    )
