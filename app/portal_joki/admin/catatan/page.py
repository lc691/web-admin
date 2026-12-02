from datetime import date
from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from .dependencies import (
    templates, CatatanRepository, RekapRepository,
    JokiRepository, KloterRepository,
)
from .helpers import validate_tanggal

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
        },
    )
