from datetime import date
from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from app.portal_joki.presentation.admin.notes.dependencies import (
    templates, CatatanRepository, RekapRepository,
    JokiRepository, KloterRepository,
)
from app.portal_joki.presentation.admin.notes.helpers import validate_tanggal

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    tanggal: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    if tanggal is None:
        tanggal = date.today().isoformat()
    validate_tanggal(tanggal)

    result = CatatanRepository.get_all(tanggal=tanggal, page=page, per_page=per_page)
    summary = RekapRepository.get_total_harian(tanggal=tanggal)
    available_assignments = CatatanRepository.get_available_assignments(tanggal=tanggal)
    assignment_stats = {"total_penugasan": len(available_assignments) + result["total"], "belum_dicatat": len(available_assignments), "sudah_dicatat": result["total"]}
    return templates.TemplateResponse(
        "portal_joki/admin/catatan/index.html",
        {
            "request": request,
            "title": "Catatan Harian",
            "tanggal": tanggal,
            "page": page,
            "pagination": result,
            "data": result["items"],
            "summary": summary,
            "joki": JokiRepository.get_active(),
            "kloter": KloterRepository.get_active(),
            "available_assignments": available_assignments,
            "assignment_stats": assignment_stats,
        },
    )
