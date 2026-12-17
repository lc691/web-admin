"""
Portal Joki - Admin Laporan Trend Routes
"""

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.reports.service import (
    BulananService,
)
from app.utils.logger import log

router = APIRouter()


@router.get(
    "/trend",
    name="portal_joki_admin_laporan_trend",
)
async def laporan_trend(
    request: Request,
    joki_id: int | None = Query(
        None,
        description="ID Joki",
    ),
    months: int = Query(
        6,
        description="Jumlah bulan",
        ge=1,
        le=24,
    ),
):
    """
    Get performance trend.
    """
    log.info(f"Trend: joki_id={joki_id}, months={months}")

    try:
        require_admin(request)

        result = BulananService.get_trend(
            joki_id=joki_id,
            months=months,
        )

        return JSONResponse(
            content=jsonable_encoder({
                "success": True,
                "data": result,
                "joki_id": joki_id,
                "months": months,
            })
        )

    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Failed to get trend: {e}")

        return JSONResponse(
            content=jsonable_encoder({
                "success": False,
                "error": str(e),
            }),
            status_code=500,
        )
