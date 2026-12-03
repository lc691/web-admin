from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token
from .dependencies import CatatanRepository, JokiRepository, KloterRepository, log
from .helpers import validate_tanggal

router = APIRouter()
BASE_URL = "/admin/portal-joki/catatan"


@router.post("/add")
def add(
    request: Request,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    jumlah_judul: int = Form(...),
    keterangan: str = Form(""),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    validate_tanggal(tanggal)
    if jumlah_judul < 1:
        raise HTTPException(400, "Jumlah judul minimal 1.")
    if not JokiRepository.get_by_id(joki_id):
        raise HTTPException(400, "Joki tidak ditemukan.")
    if not KloterRepository.get_by_id(kloter_id):
        raise HTTPException(400, "Kloter tidak ditemukan.")

    # Harga tidak diterima dari browser. Repository mengambil harga terkini
    # dari Master Joki dan menyimpannya sebagai snapshot transaksi.
    CatatanRepository.create(
        tanggal=tanggal,
        joki_id=joki_id,
        kloter_id=kloter_id,
        jumlah_judul=jumlah_judul,
        keterangan=keterangan.strip(),
    )
    log.info(f"[CATATAN] berhasil tambah untuk tanggal {tanggal}")
    return RedirectResponse(f"{BASE_URL}?tanggal={tanggal}&success=1", status_code=303)
