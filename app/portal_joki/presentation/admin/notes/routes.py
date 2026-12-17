from datetime import date
from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from app.portal_joki.modules.notes.service import CatatanService
from app.portal_joki.presentation.admin.notes.dependencies import templates
from app.portal_joki.presentation.admin.notes.helpers import validate_tanggal

router = APIRouter()

@router.get("/", response_class=HTMLResponse)
def index(request: Request, tanggal: str | None = None, page: int = Query(1, ge=1), per_page: int = Query(20, ge=1, le=100)):
    if tanggal is None:
        tanggal = date.today().isoformat()
    validate_tanggal(tanggal)
    result = CatatanService.get_daily_page(tanggal=tanggal, page=page, per_page=per_page)
    pagination = result["pagination"]
    return templates.TemplateResponse(
        "portal_joki/admin/catatan/index.html",
        {
            "request": request,
            "title": "Catatan Harian",
            "tanggal": tanggal,
            "page": page,
            "pagination": pagination,
            "data": pagination["items"],
            "summary": result["summary"],
            "joki": result["joki"],
            "kloter": result["kloter"],
            "available_assignments": result["available_assignments"],
            "assignment_stats": result["assignment_stats"],
        },
    )
