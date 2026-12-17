from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.modules.notes.service import CatatanService
from app.portal_joki.presentation.admin.notes.dependencies import log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"

@router.post("/add")
def add(request: Request, penugasan_id: int = Form(...), keterangan: str = Form(""), csrf_token: str = Form("")):
    require_csrf_token(request, csrf_token)
    try:
        CatatanService.create_from_assignment(penugasan_id, keterangan)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    log.info(f"[CATATAN] berhasil dibuat dari penugasan_id={penugasan_id}")
    return RedirectResponse(f"{BASE_URL}?success=1", status_code=303)
