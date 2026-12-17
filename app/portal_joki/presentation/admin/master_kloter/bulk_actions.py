from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.csrf import require_csrf_token
from app.portal_joki.modules.master_kloter.service import KloterError, KloterService
from app.portal_joki.presentation.admin.master_kloter.http_errors import (
    web_http_exception,
)
from app.utils.logger import log


router = APIRouter()


def _parse_ids(ids: str) -> list[int]:
    if not ids:
        raise HTTPException(status_code=400, detail="IDs tidak boleh kosong")

    parts = [value.strip() for value in ids.split(",") if value.strip()]
    if not parts or any(not value.isdigit() for value in parts):
        raise HTTPException(status_code=400, detail="IDs tidak valid")

    return list(dict.fromkeys(int(value) for value in parts))


@router.post("/bulk-delete")
def bulk_delete(
    request: Request,
    ids: str = Form(...),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    id_list = _parse_ids(ids)
    try:
        result = KloterService.bulk_delete(id_list)
    except KloterError as error:
        raise web_http_exception(error)
    except Exception as exc:
        log.exception("Bulk delete Kloter failed")
        raise HTTPException(
            status_code=500,
            detail="Gagal menghapus data Kloter.",
        ) from exc

    deleted = result["deleted"]
    return RedirectResponse(
        f"/admin/portal-joki/kloter/?deleted={deleted}",
        status_code=303,
    )


@router.post("/bulk-status")
def bulk_status(
    request: Request,
    ids: str = Form(...),
    aktif: bool = Form(...),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    id_list = _parse_ids(ids)
    try:
        updated = KloterService.bulk_update_status(id_list, aktif)
    except KloterError as error:
        raise web_http_exception(error)
    except Exception as exc:
        log.exception("Bulk status update failed for Kloter")
        raise HTTPException(
            status_code=500,
            detail="Gagal mengubah status Kloter.",
        ) from exc

    return RedirectResponse(
        f"/admin/portal-joki/kloter/?updated={updated}",
        status_code=303,
    )
