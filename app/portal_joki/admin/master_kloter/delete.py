from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse

from .dependencies import KloterRepository, logger

router = APIRouter()


@router.post("/delete/{kloter_id}")
def delete(kloter_id: int):
    try:
        existing_item = KloterRepository.get_by_id(kloter_id)
        if not existing_item:
            raise HTTPException(
                status_code=404,
                detail=f"Data kloter dengan ID {kloter_id} tidak ditemukan.",
            )

        KloterRepository.delete(kloter_id)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error deleting kloter ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail=f"Gagal menghapus data kloter: {str(exc)}",
        ) from exc

    return RedirectResponse("/admin/portal-joki/kloter/?deleted=1", status_code=303)
