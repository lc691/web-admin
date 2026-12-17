"""
Portal Joki - Dashboard Refresh

Dashboard refresh endpoint.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.dashboard.service import DashboardFeatureService as DashboardService
from app.utils.logger import log
from app.portal_joki.presentation.admin.dashboard.helpers import format_dashboard_result

router = APIRouter()


@router.post(
    "/refresh",
    name="portal_joki_admin_dashboard_refresh",
)
async def refresh(request: Request):
    """
    Refresh dashboard data.
    """

    # Validasi autentikasi dan CSRF di luar try.
    # Agar HTTPException 401/403 tidak berubah menjadi HTTP 500.
    require_admin(request)
    require_csrf_token(
        request,
        request.headers.get("X-CSRF-Token", ""),
    )

    log.info("Admin dashboard refresh")

    try:
        result = DashboardService.execute_admin()
        data = format_dashboard_result(result)

        return JSONResponse(
            {
                "success": True,
                "message": "Dashboard data refreshed.",
                "data": data,
                "generated_at": datetime.now().isoformat(),
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        log.error(f"Failed to refresh dashboard: {e}")

        return JSONResponse(
            {
                "success": False,
                "error": str(e),
            },
            status_code=500,
        )
