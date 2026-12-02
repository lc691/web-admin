from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import RedirectResponse

from .dependencies import KloterRepository, logger

router = APIRouter()


@router.post("/add")
def add(
    kode: str = Form(...),
    nama: str = Form(...),
    keterangan: str = Form(""),
    urutan: int = Form(0),
    aktif: bool = Form(True),
):
    try:
        if KloterRepository.exists_kode(kode):
            raise HTTPException(status_code=400, detail="Kode sudah digunakan.")

        if KloterRepository.exists_nama(nama):
            raise HTTPException(status_code=400, detail="Nama sudah digunakan.")

        KloterRepository.create(
            kode=kode,
            nama=nama,
            keterangan=keterangan,
            urutan=urutan,
            aktif=aktif,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error adding kloter")
        raise HTTPException(
            status_code=500,
            detail=f"Gagal menambah data kloter: {str(exc)}",
        ) from exc

    return RedirectResponse("/admin/portal-joki/kloter/?success=1", status_code=303)
