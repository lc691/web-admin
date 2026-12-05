"""
Portal Joki - Dashboard Routes
"""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.dashboard.routes import router as page_router
from app.portal_joki.presentation.admin.dashboard.queries import router as data_router
from app.portal_joki.presentation.admin.dashboard.summary import router as summary_router
from app.portal_joki.presentation.admin.dashboard.today import router as today_router
from app.portal_joki.presentation.admin.dashboard.upload_summary import router as uploads_router
from app.portal_joki.presentation.admin.dashboard.top_joki import router as top_joki_router
from app.portal_joki.presentation.admin.dashboard.latest_reviews import router as latest_review_router
from app.portal_joki.presentation.admin.dashboard.quick_stats import router as quick_stats_router
from app.portal_joki.presentation.admin.dashboard.chart_queries import router as chart_data_router
from app.portal_joki.presentation.admin.dashboard.refresh import router as refresh_router

router = APIRouter(
    prefix="/dashboard",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(data_router)
router.include_router(summary_router)
router.include_router(today_router)
router.include_router(uploads_router)
router.include_router(top_joki_router)
router.include_router(latest_review_router)
router.include_router(quick_stats_router)
router.include_router(chart_data_router)
router.include_router(refresh_router)

__all__ = ["router"]
