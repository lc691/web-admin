from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from app.core.csrf import require_csrf_token

from app.portal_joki.presentation.admin.master_kloter.dependencies import KloterRepository, logger

router = APIRouter()


def _parse_ids(ids: str) -> list[int]:
    if not ids:
        raise HTTPException(status_code=400, detail="IDs tidak boleh kosong")

    parts = [value.strip() for value in ids.split(",") if value.strip()]
    if not parts or any(not value.isdigit() for value in parts):
        raise HTTPException(status_code=400, detail="IDs tidak valid")

    # Hindari pemrosesan ID ganda dari payload form.
    return list(dict.fromkeys(int(value) for value in parts))


@router.post("/bulk-delete")
def bulk_delete(
    request: Request,
    ids: str = Form(...),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    id_list = _parse_ids(ids)
    deleted = 0

    for kloter_id in id_list:
        try:
            KloterRepository.delete(kloter_id)
            deleted += 1
        except Exception:
            logger.exception("Error deleting kloter %s", kloter_id)

    return RedirectResponse(f"/admin/portal-joki/kloter/?deleted={deleted}", status_code=303)


@router.post("/bulk-status")
def bulk_status(
    request: Request,
    ids: str = Form(...),
    aktif: bool = Form(...),
    csrf_token: str = Form(""),
):
    require_csrf_token(request, csrf_token)
    id_list = _parse_ids(ids)
    updated = KloterRepository.bulk_update_status(id_list, aktif)

    return RedirectResponse(f"/admin/portal-joki/kloter/?updated={updated}", status_code=303)
