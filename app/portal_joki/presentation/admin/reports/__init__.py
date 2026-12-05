"""
Portal Joki - Admin Laporan Routes
"""

from fastapi import APIRouter

from app.portal_joki.presentation.admin.reports.routes import router as page_router
from app.portal_joki.presentation.admin.reports.daily import router as harian_router
from app.portal_joki.presentation.admin.reports.monthly import router as bulanan_router
from app.portal_joki.presentation.admin.reports.statistics import router as statistik_router
from app.portal_joki.presentation.admin.reports.summary import router as rekap_router
from app.portal_joki.presentation.admin.reports.trends import router as trend_router
from app.portal_joki.presentation.admin.reports.yearly import router as tahunan_router
from app.portal_joki.presentation.admin.reports.comparison import router as perbandingan_router
from app.portal_joki.presentation.admin.reports.export import router as export_router
from app.portal_joki.presentation.admin.reports.date_range import router as range_report_router

router = APIRouter(
    prefix="/laporan",
    tags=["Portal Joki Admin"],
)

router.include_router(page_router)
router.include_router(harian_router)
router.include_router(bulanan_router)
router.include_router(statistik_router)
router.include_router(rekap_router)
router.include_router(trend_router)
router.include_router(tahunan_router)
router.include_router(perbandingan_router)
router.include_router(export_router)
router.include_router(range_report_router)
