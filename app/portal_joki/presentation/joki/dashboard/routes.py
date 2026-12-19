"""Dashboard page and AJAX data for the signed-in Joki."""
from fastapi import APIRouter, Depends, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_joki
from app.portal_joki.modules.dashboard.service import DashboardFeatureService as DashboardService
from app.core.templates import templates

router = APIRouter(tags=["Portal Joki Dashboard"])
android_router = APIRouter(tags=["Android Joki Dashboard"])


def _dashboard_payload(result) -> dict:
    return {
        "summary": result.summary,
        "today": result.today,
        "calendar": result.calendar,
        "recent_uploads": result.recent_uploads,
        "progress": result.progress,
    }


def _dashboard_context(request: Request, user: dict, result) -> dict:
    return {
        "request": request,
        "title": "Dashboard",
        "active_page": "dashboard",
        "user": user,
        "summary": result.summary,
        "today": result.today,
        "calendar": result.calendar,
        "recent_uploads": result.recent_uploads,
        "progress": result.progress,
    }


@router.get("/dashboard", name="portal_joki_dashboard")
async def dashboard(request: Request, user=Depends(get_current_joki)):
    result = DashboardService.execute(joki_id=user["id"])
    return templates.TemplateResponse(
        "portal_joki/joki/dashboard/index.html",
        _dashboard_context(request, user, result),
    )


@router.get("/dashboard/data", name="portal_joki_dashboard_data")
async def dashboard_data(user=Depends(get_current_joki)):
    result = DashboardService.execute(joki_id=user["id"])
    return {"success": True, **_dashboard_payload(result)}


@android_router.get("/data", name="portal_joki_android_dashboard_data")
async def android_dashboard_data(user=Depends(get_current_joki)):
    """Dashboard JSON untuk Android dengan sumber data yang sama seperti Web."""
    result = DashboardService.execute(joki_id=user["id"])
    return JSONResponse(
        content=jsonable_encoder({"success": True, "data": _dashboard_payload(result)})
    )
