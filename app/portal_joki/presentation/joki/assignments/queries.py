"""JSON assignment queries shared by the Web portal and Android API."""

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_joki
from app.portal_joki.modules.assignments.service import AssignmentService

router = APIRouter()
android_router = APIRouter()


@android_router.get("", name="portal_joki_android_penugasan_list")
@router.get("/data", name="portal_joki_penugasan_data")
async def penugasan_data(user=Depends(get_current_joki)):
    # Scope is always derived from the authenticated session, never a query arg.
    result = AssignmentService.list_by_joki(user["id"])

    response_data = {
        "success": bool(result.success),
        "message": result.message,
        "data": result.data or [],
        "stats": AssignmentService.count_by_status(user["id"]) if result.success else {},
    }

    return JSONResponse(
        content=jsonable_encoder(response_data)
    )


@android_router.get("/{penugasan_id}", name="portal_joki_android_penugasan_detail")
@router.get("/{penugasan_id}/data", name="portal_joki_penugasan_detail_data")
async def penugasan_detail_data(penugasan_id: int, user=Depends(get_current_joki)):
    """JSON detail untuk Android dengan pembatasan pemilik yang sama seperti Web."""
    result = AssignmentService.detail(
        penugasan_id=penugasan_id,
        joki_id=user["id"],
    )

    return JSONResponse(
        content=jsonable_encoder(result.to_dict()),
        status_code=200 if result.success else 404,
    )
