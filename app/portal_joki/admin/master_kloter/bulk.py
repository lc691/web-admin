from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import RedirectResponse

from .dependencies import KloterRepository, logger

router = APIRouter()


def _parse_ids(ids: str) -> list[int]:
    if not ids:
        raise HTTPException(status_code=400, detail="IDs tidak boleh kosong")

    id_list = [int(value) for value in ids.split(",") if value.strip().isdigit()]
    if not id_list:
        raise HTTPException(status_code=400, detail="IDs tidak valid")

    return id_list


@router.post("/bulk-delete")
def bulk_delete(ids: str = Form(...)):
    id_list = _parse_ids(ids)
    deleted = 0

    for kloter_id in id_list:
        try:
            KloterRepository.delete(kloter_id)
            deleted += 1
        except Exception:
            logger.exception("Error deleting kloter %s", kloter_id)

    return RedirectResponse(f"/kloter?deleted={deleted}", status_code=303)


@router.post("/bulk-status")
def bulk_status(
    ids: str = Form(...),
    aktif: bool = Form(...),
):
    id_list = _parse_ids(ids)
    updated = KloterRepository.bulk_update_status(id_list, aktif)

    return RedirectResponse(f"/kloter?updated={updated}", status_code=303)
