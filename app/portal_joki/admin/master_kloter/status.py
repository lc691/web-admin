from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse

from .dependencies import KloterRepository, logger

router = APIRouter()


@router.post("/toggle/{kloter_id}")
def toggle(kloter_id: int):
    try:
        existing_item = KloterRepository.get_by_id(kloter_id)
        if not existing_item:
            raise HTTPException(
                status_code=404,
                detail=f"Data kloter dengan ID {kloter_id} tidak ditemukan.",
            )

        KloterRepository.toggle_status(kloter_id)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error toggling kloter ID %s", kloter_id)
        raise HTTPException(
            status_code=500,
            detail=f"Gagal mengubah status kloter: {str(exc)}",
        ) from exc

    return RedirectResponse("/admin/portal-joki/kloter/?toggled=1", status_code=303)
