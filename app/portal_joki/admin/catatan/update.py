from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from app.core.csrf import require_csrf_token
from .dependencies import templates, CatatanRepository, JokiRepository, KloterRepository, log
from .helpers import validate_tanggal

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"


@router.get("/edit/{catatan_id}", response_class=HTMLResponse)
def edit(request: Request, catatan_id: int):
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    return templates.TemplateResponse(
        "portal_joki/admin/catatan/form.html",
        {
            "request": request,
            "title": "Edit Catatan",
            "item": item,
            "joki": JokiRepository.get_active(),
            "kloter": KloterRepository.get_active(),
        },
    )


@router.post("/edit/{catatan_id}")
def update(
    request: Request,
    catatan_id: int,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    jumlah_judul: int = Form(...),
    keterangan: str = Form(""),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    validate_tanggal(tanggal)
    if jumlah_judul < 1:
        raise HTTPException(400, "Jumlah judul minimal 1.")
    if not JokiRepository.get_by_id(joki_id):
        raise HTTPException(400, "Joki tidak ditemukan.")
    if not KloterRepository.get_by_id(kloter_id):
        raise HTTPException(400, "Kloter tidak ditemukan.")

    # Repository mengambil harga Master Joki dan memperbarui snapshot harga.
    CatatanRepository.update(
        catatan_id=catatan_id,
        tanggal=tanggal,
        joki_id=joki_id,
        kloter_id=kloter_id,
        jumlah_judul=jumlah_judul,
        keterangan=keterangan.strip(),
    )
    log.info(f"[CATATAN] berhasil update id={catatan_id}")
    return RedirectResponse(f"{BASE_URL}?tanggal={tanggal}&updated=1", status_code=303)
