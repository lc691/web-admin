from fastapi import APIRouter, HTTPException

from app.portal_joki.modules.master_kloter.service import KloterError, KloterService


router = APIRouter()


@router.get("/api")
def api_get_all(keyword: str = ""):
    data = KloterService.get_all(keyword=keyword or None)
    return {
        "success": True,
        "data": data,
        "total": len(data),
    }


@router.get("/api/stats")
def api_get_stats():
    return {"success": True, "data": KloterService.statistics()}


@router.get("/api/{kloter_id}")
def api_get_by_id(kloter_id: int):
    try:
        item = KloterService.get(kloter_id)
        return {"success": True, "data": item}
    except KloterError as error:
        if error.code == "not_found":
            raise HTTPException(status_code=404, detail=error.message)
        raise HTTPException(status_code=500, detail=error.message)
