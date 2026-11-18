from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import RedirectResponse
from .dependencies import CatatanRepository, log
from .helpers import validate_tanggal

router = APIRouter()

@router.post("/add")
def add(
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    jumlah_judul: int = Form(...),
    keterangan: str = Form(""),
):
    validate_tanggal(tanggal)
    if jumlah_judul <= 0:
        raise HTTPException(400, "Jumlah judul harus lebih dari 0.")
    if joki_id <= 0:
        raise HTTPException(400, "Joki harus dipilih.")
    if kloter_id <= 0:
        raise HTTPException(400, "Kloter harus dipilih.")

    log.info(f"[CATATAN] tambah: joki_id={joki_id}, kloter_id={kloter_id}, jumlah={jumlah_judul}")
    CatatanRepository.create(
        tanggal=tanggal, joki_id=joki_id, kloter_id=kloter_id,
        jumlah_judul=jumlah_judul, keterangan=keterangan,
    )
    log.info(f"[CATATAN] berhasil tambah untuk tanggal {tanggal}")
    return RedirectResponse(f"/catatan?tanggal={tanggal}&success=1", status_code=303)
