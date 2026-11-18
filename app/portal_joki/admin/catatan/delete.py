from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from .dependencies import CatatanRepository, log

router = APIRouter()

@router.post("/delete/{catatan_id}")
def delete(catatan_id: int):
    item = CatatanRepository.get_by_id(catatan_id)
    if item is None:
        raise HTTPException(404, "Catatan tidak ditemukan.")
    log.info(f"[CATATAN] delete id={catatan_id}")
    CatatanRepository.delete(catatan_id)
    log.info(f"[CATATAN] berhasil delete id={catatan_id}")
    return RedirectResponse(
        f"/catatan?tanggal={item['tanggal']}&deleted=1", status_code=303
    )
