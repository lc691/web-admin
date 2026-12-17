from datetime import date
from fastapi import APIRouter, Query
from app.portal_joki.modules.notes.service import CatatanService
from app.portal_joki.modules.recaps.service import RekapService
from app.portal_joki.presentation.admin.notes.helpers import validate_tanggal

router = APIRouter()

@router.get("/api")
def api_get_by_date(tanggal: str | None = None, page: int = Query(1, ge=1)):
    if tanggal is None:
        tanggal = date.today().isoformat()
    validate_tanggal(tanggal)
    result = CatatanService.list_by_date(tanggal=tanggal, page=page, per_page=20)
    return {
        "success": True,
        "data": result["items"],
        "pagination": {
            "page": result["page"],
            "per_page": result["per_page"],
            "total": result["total"],
            "total_pages": result["total_pages"],
        },
        "summary": RekapService.get_total_harian(tanggal),
    }
