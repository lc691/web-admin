from fastapi import APIRouter, HTTPException

from app.portal_joki.presentation.admin.master_kloter.dependencies import KloterRepository

router = APIRouter()


@router.get("/api")
def api_get_all(keyword: str = ""):
    data = KloterRepository.get_all(keyword)
    return {
        "success": True,
        "data": data,
        "total": len(data),
    }


# Route statis harus dideklarasikan sebelum route dinamis /api/{kloter_id}.
@router.get("/api/stats")
def api_get_stats():
    stats = KloterRepository.get_statistics()
    return {"success": True, "data": stats}


@router.get("/api/{kloter_id}")
def api_get_by_id(kloter_id: int):
    item = KloterRepository.get_by_id(kloter_id)
    if not item:
        raise HTTPException(status_code=404, detail="Kloter tidak ditemukan")

    return {"success": True, "data": item}
