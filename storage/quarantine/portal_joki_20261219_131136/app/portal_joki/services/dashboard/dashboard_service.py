"""Compatibility exports; the dashboard implementation lives in modules.dashboard."""

from app.portal_joki.modules.dashboard.service import (
    DashboardFeatureService,
    DashboardResult,
    DashboardService,
    dashboard_service,
)

__all__ = [
    "DashboardFeatureService",
    "DashboardResult",
    "DashboardService",
    "dashboard_service",
]
