from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from .dependencies import (
    templates, CatatanRepository, JokiRepository, KloterRepository, log,
)
from .helpers import validate_tanggal

router = APIRouter()

@router.get("/edit/{catatan_id}", response_class=HTMLResponse)
def edit(request: Request, catatan_id: int):
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    return templates.TemplateResponse("catatan/form.html", {
        "request": request, "title": "Edit Catatan", "item": item,
        "joki": JokiRepository.get_active(), "kloter": KloterRepository.get_active(),
    })

@router.post("/edit/{catatan_id}")
def update(
    catatan_id: int,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    jumlah_judul: int = Form(...),
    keterangan: str = Form(""),
):
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    validate_tanggal(tanggal)
    if jumlah_judul <= 0:
        raise HTTPException(400, "Jumlah judul harus lebih dari 0.")
    if joki_id <= 0:
        raise HTTPException(400, "Joki harus dipilih.")
    if kloter_id <= 0:
        raise HTTPException(400, "Kloter harus dipilih.")

    log.info(f"[CATATAN] update id={catatan_id}")
    CatatanRepository.update(
        catatan_id=catatan_id, tanggal=tanggal, joki_id=joki_id,
        kloter_id=kloter_id, jumlah_judul=jumlah_judul, keterangan=keterangan,
    )
    log.info(f"[CATATAN] berhasil update id={catatan_id}")
    return RedirectResponse(f"/catatan?tanggal={tanggal}&success=1", status_code=303)
