"""AJAX data endpoints for the current Joki only."""

from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_joki
from app.portal_joki.services.assignments.list_service import ListService

router = APIRouter()


@router.get("/data", name="portal_joki_penugasan_data")
async def penugasan_data(user=Depends(get_current_joki)):
    # Scope is always derived from the authenticated session, never a query arg.
    result = ListService.by_joki(user["id"])

    response_data = {
        "success": bool(result.success),
        "message": result.message,
        "data": result.data or [],
    }

    return JSONResponse(
        content=jsonable_encoder(response_data)
    )
