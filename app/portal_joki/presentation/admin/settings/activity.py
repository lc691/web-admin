"""Portal Joki admin activity-history page."""

import math
from urllib.parse import urlencode

from fastapi import APIRouter, Query, Request

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.modules.admin_activity.service import AdminActivityService


router = APIRouter(prefix="/pengaturan/aktivitas", tags=["Portal Joki Admin"])
PAGE_SIZE = 40


@router.get("/", name="portal_joki_admin_activity")
async def activity_page(
    request: Request,
    page: int = Query(1, ge=1),
    q: str = Query("", max_length=100),
    module: str = Query("", max_length=80),
):
    require_admin(request)
    modules = AdminActivityService.list_modules()
    selected_module = module if module in modules else ""
    rows, total = AdminActivityService.list_page(
        page=page,
        page_size=PAGE_SIZE,
        module=selected_module or None,
        search=q.strip() or None,
    )
    total_pages = max(1, math.ceil(total / PAGE_SIZE))
    if page > total_pages:
        page = total_pages
        rows, total = AdminActivityService.list_page(
            page=page,
            page_size=PAGE_SIZE,
            module=selected_module or None,
            search=q.strip() or None,
        )

    def page_url(target_page: int) -> str:
        query = {"page": target_page}
        if q.strip():
            query["q"] = q.strip()
        if selected_module:
            query["module"] = selected_module
        return f"/admin/portal-joki/pengaturan/aktivitas?{urlencode(query)}"

    return templates.TemplateResponse(
        "portal_joki/admin/settings/activity/index.html",
        {
            "request": request,
            "title": "Riwayat Aktivitas",
            "activities": rows,
            "modules": modules,
            "selected_module": selected_module,
            "q": q,
            "page": page,
            "page_size": PAGE_SIZE,
            "total": total,
            "total_pages": total_pages,
            "previous_url": page_url(page - 1) if page > 1 else None,
            "next_url": page_url(page + 1) if page < total_pages else None,
        },
    )
