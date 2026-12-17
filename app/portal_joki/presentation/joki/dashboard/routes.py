"""Dashboard page and AJAX data for the signed-in Joki."""
from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates

from app.dependencies.auth import get_current_joki
from app.portal_joki.modules.dashboard.service import DashboardFeatureService as DashboardService
from app.core.templates import templates

router = APIRouter(tags=["Portal Joki Dashboard"])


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
        "portal_joki/joki/dashboard.html",
        _dashboard_context(request, user, result),
    )


@router.get("/dashboard/data", name="portal_joki_dashboard_data")
async def dashboard_data(user=Depends(get_current_joki)):
    result = DashboardService.execute(joki_id=user["id"])
    return {
        "success": True,
        "summary": result.summary,
        "today": result.today,
        "calendar": result.calendar,
        "recent_uploads": result.recent_uploads,
        "progress": result.progress,
    }
