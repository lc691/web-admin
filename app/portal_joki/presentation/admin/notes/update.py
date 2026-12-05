from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.core.csrf import require_csrf_token
from app.portal_joki.presentation.admin.notes.dependencies import templates, CatatanRepository, log

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"

@router.get("/edit/{catatan_id}", response_class=HTMLResponse)
def edit(request: Request, catatan_id: int):
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None: raise HTTPException(404, "Catatan tidak ditemukan.")
    return templates.TemplateResponse("portal_joki/admin/catatan/form.html", {"request": request, "title": "Edit Catatan", "item": item})

@router.post("/edit/{catatan_id}")
def update(request: Request, catatan_id: int, keterangan: str = Form(""), csrf_token: str = Form("")):
    require_csrf_token(request, csrf_token)
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None: raise HTTPException(404, "Catatan tidak ditemukan.")
    with __import__("app.core.database", fromlist=["get_clean_dict_cursor"]).get_clean_dict_cursor(commit=True) as cur:
        cur.execute("UPDATE catatan SET keterangan=%s, updated_at=NOW() WHERE id=%s", (keterangan.strip(), catatan_id))
    log.info(f"[CATATAN] keterangan diperbarui id={catatan_id}")
    return RedirectResponse(f"{BASE_URL}?updated=1", status_code=303)
