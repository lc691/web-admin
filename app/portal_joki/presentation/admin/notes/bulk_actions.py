from datetime import date
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.presentation.admin.notes.dependencies import CatatanRepository, log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"


@router.post("/bulk-delete")
def bulk_delete(request: Request, ids: str = Form(...)):
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    raw_ids = [value.strip() for value in ids.split(",") if value.strip()]
    if not raw_ids or any(not value.isdigit() or int(value) <= 0 for value in raw_ids):
        raise HTTPException(400, "Daftar ID tidak valid.")
    id_list = list(dict.fromkeys(int(value) for value in raw_ids))
    first_item = CatatanRepository.get_by_id(id_list[0])
    deleted = CatatanRepository.bulk_delete(id_list)
    log.info(f"[CATATAN] bulk delete: {deleted} catatan dihapus")
    tanggal = first_item["tanggal"] if first_item else date.today().isoformat()
    return RedirectResponse(f"{BASE_URL}?tanggal={tanggal}&deleted={deleted}", status_code=303)
