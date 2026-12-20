"""HTML pages for the Joki's assignments."""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_joki, get_current_joki_id
from app.portal_joki.modules.assignments.service import AssignmentService
from app.portal_joki.modules.uploads.service import UploadFeatureService
from app.core.templates import templates
from app.portal_joki.presentation.joki.assignments.helpers import status_label, status_color

router = APIRouter()


@router.get("/", name="portal_joki_penugasan")
async def penugasan_page(request: Request, user=Depends(get_current_joki)):
    return templates.TemplateResponse(
        "portal_joki/joki/penugasan/index.html",
        {"request": request, "title": "Penugasan", "active_page": "penugasan", "user": user},
    )


@router.get("/{penugasan_id}", name="portal_joki_penugasan_detail")
async def penugasan_detail(
    request: Request,
    penugasan_id: int,
    joki_id: int = Depends(get_current_joki_id),
    user=Depends(get_current_joki),
):
    result = AssignmentService.detail(
        penugasan_id=penugasan_id,
        joki_id=joki_id,
        include_related=True,
    )

    if not result.success:
        return JSONResponse(
            status_code=404,
            content={"success": False, "message": result.message},
        )

    uploads = UploadFeatureService.list_by_assignment(penugasan_id)
    uploads = [dict(item) for item in uploads]

    # Ambil riwayat review dari result.related
    reviews = result.related.get("reviews", []) or []
    reviews = [dict(item) for item in reviews]

    for item in uploads:
        item["view_url"] = (
            f"/portal-joki/penugasan/{penugasan_id}/upload/{item['id']}/file"
        )

    return templates.TemplateResponse(
        "portal_joki/joki/penugasan/detail.html",
        {
            "request": request,
            "title": "Detail Penugasan",
            "active_page": "penugasan",
            "user": user,
            "penugasan": result.data,
            "reviews": reviews,
            "uploads": uploads,
            "csrf_token": user.get("_csrf_token", ""),
            "upload_success": request.query_params.get("upload") == "success",
            "get_status_label": status_label,
            "get_status_color": status_color,
        },
    )
