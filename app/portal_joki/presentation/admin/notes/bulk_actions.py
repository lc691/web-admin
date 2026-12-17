from datetime import date
from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.modules.notes.service import CatatanService
from app.portal_joki.presentation.admin.notes.dependencies import log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"

@router.post("/bulk-delete")
def bulk_delete(request: Request, ids: str = Form(...)):
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))
    raw_ids = [value.strip() for value in ids.split(",") if value.strip()]
    if not raw_ids or any(not value.isdigit() or int(value) <= 0 for value in raw_ids):
        raise HTTPException(400, "Daftar ID tidak valid.")
    try:
        result = CatatanService.bulk_delete(raw_ids)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    log.info(f"[CATATAN] bulk delete: {result['deleted']} catatan dihapus")
    tanggal = result["tanggal"] or date.today().isoformat()
    return RedirectResponse(f"{BASE_URL}?tanggal={tanggal}&deleted={result['deleted']}", status_code=303)
