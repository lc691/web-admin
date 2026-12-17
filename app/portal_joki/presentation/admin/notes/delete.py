from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.modules.notes.service import CatatanNotFound, CatatanService
from app.portal_joki.presentation.admin.notes.dependencies import log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"

@router.post("/delete/{catatan_id}")
def delete(request: Request, catatan_id: int, csrf_token: str = Form("")):
    require_csrf_token(request, csrf_token)
    try:
        item = CatatanService.delete(catatan_id)
    except CatatanNotFound:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    log.info(f"[CATATAN] berhasil delete id={catatan_id}")
    return RedirectResponse(f"{BASE_URL}?tanggal={item['tanggal']}&deleted=1", status_code=303)
