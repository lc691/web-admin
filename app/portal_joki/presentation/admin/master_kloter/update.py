from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.csrf import require_csrf_token
from app.portal_joki.modules.master_kloter.service import KloterError, KloterService
from app.portal_joki.presentation.admin.master_kloter.http_errors import (
    web_http_exception,
)
from app.utils.logger import log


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
        KloterService.update(
            kloter_id,
            kode=kode,
            nama=nama,
            keterangan=keterangan,
            urutan=urutan,
            aktif=aktif,
        )
    except KloterError as error:
        raise web_http_exception(error)
    except Exception as exc:
        log.exception("Error updating Kloter ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail="Gagal mengubah data Kloter.",
        ) from exc

    return RedirectResponse("/admin/portal-joki/kloter/?success=1", status_code=303)
