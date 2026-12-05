from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.presentation.admin.notes.dependencies import CatatanRepository, log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"


@router.post("/delete/{catatan_id}")
def delete(
    request: Request,
    catatan_id: int,
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    CatatanRepository.delete(catatan_id)
    log.info(f"[CATATAN] berhasil delete id={catatan_id}")
    return RedirectResponse(f"{BASE_URL}?tanggal={item['tanggal']}&deleted=1", status_code=303)
