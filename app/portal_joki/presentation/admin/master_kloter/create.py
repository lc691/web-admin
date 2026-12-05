from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token

from app.portal_joki.presentation.admin.master_kloter.dependencies import KloterRepository, logger

router = APIRouter()


@router.post("/add")
def add(
    request: Request,
    kode: str = Form(...),
    nama: str = Form(...),
    keterangan: str = Form(""),
    urutan: int = Form(0),
    aktif: bool = Form(True),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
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
