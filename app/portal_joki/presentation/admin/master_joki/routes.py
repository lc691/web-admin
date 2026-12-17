from typing import Optional

from fastapi import APIRouter, Query, Request

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.modules.master_joki.service import MasterJokiService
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
        context["joki_list"] = MasterJokiService.list(
            q=q,
            status=status,
            page=page,
            limit=20,
        )
    except Exception as exc:
        log.exception("Gagal memuat Master Joki: %s", exc)
        context["error"] = "Gagal memuat data joki."

    return templates.TemplateResponse(
        "portal_joki/admin/master_joki/index.html",
        context,
    )
