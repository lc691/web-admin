"""
Portal Joki - Admin Calendar Routes
"""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.calendar.routes import router as page_router
from app.portal_joki.presentation.admin.calendar.day_view import router as day_router
from app.portal_joki.presentation.admin.calendar.queries import router as data_router
from app.portal_joki.presentation.admin.calendar.week_view import router as week_router
from app.portal_joki.presentation.admin.calendar.statistics import router as stats_router
from app.portal_joki.presentation.admin.calendar.holiday_queries import router as holidays_router

router = APIRouter(
    prefix="/calendar",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(day_router)
router.include_router(data_router)
router.include_router(week_router)
router.include_router(stats_router)
router.include_router(holidays_router)

__all__ = ["router"]
