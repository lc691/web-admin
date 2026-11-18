from datetime import date
from fastapi import APIRouter, Form, HTTPException
from fastapi.responses import RedirectResponse
from .dependencies import CatatanRepository, log

router = APIRouter()

@router.post("/bulk-delete")
def bulk_delete(ids: str = Form(...)):
    if not ids:
        raise HTTPException(400, "IDs tidak boleh kosong")
    id_list = [int(value) for value in ids.split(",") if value.isdigit()]
    if not id_list:
        raise HTTPException(400, "IDs tidak valid")

    first_item = CatatanRepository.get_by_id(id_list[0])
    deleted = 0
    for catatan_id in id_list:
        try:
            CatatanRepository.delete(catatan_id)
            deleted += 1
        except Exception as exc:
            log.error(f"[CATATAN] gagal delete id={catatan_id}: {str(exc)}")

    log.info(f"[CATATAN] bulk delete: {deleted} catatan dihapus")
    tanggal = first_item["tanggal"] if first_item else date.today().isoformat()
    return RedirectResponse(
        f"/catatan?tanggal={tanggal}&deleted={deleted}", status_code=303
    )
