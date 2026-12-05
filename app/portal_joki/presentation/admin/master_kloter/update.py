from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token

from app.portal_joki.presentation.admin.master_kloter.dependencies import KloterRepository, logger

router = APIRouter()


@router.post("/edit/{kloter_id}")
def edit(
    request: Request,
    kloter_id: int,
    kode: str = Form(...),
    nama: str = Form(...),
    keterangan: str = Form(""),
    urutan: int = Form(0),
    aktif: bool = Form(True),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    try:
        existing_item = KloterRepository.get_by_id(kloter_id)
        if not existing_item:
            raise HTTPException(
                status_code=404,
                detail=f"Data kloter dengan ID {kloter_id} tidak ditemukan.",
            )

        if KloterRepository.exists_kode(kode, exclude_id=kloter_id):
            raise HTTPException(status_code=400, detail="Kode sudah digunakan.")

        if KloterRepository.exists_nama(nama, exclude_id=kloter_id):
            raise HTTPException(status_code=400, detail="Nama sudah digunakan.")

        KloterRepository.update(
            kloter_id=kloter_id,
            kode=kode,
            nama=nama,
            keterangan=keterangan,
            urutan=urutan,
            aktif=aktif,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error updating kloter ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail=f"Gagal mengupdate data kloter: {str(exc)}",
        ) from exc

    return RedirectResponse("/admin/portal-joki/kloter/?success=1", status_code=303)
