"""Canonical Android API aliases for Admin Portal Joki modules."""

from fastapi import APIRouter, Depends

from app.dependencies.auth import require_admin
from app.portal_joki.presentation.admin.calendar.day_view import router as calendar_day_router
from app.portal_joki.presentation.admin.calendar.holiday_queries import router as calendar_holiday_router
from app.portal_joki.presentation.admin.calendar.queries import router as calendar_data_router
from app.portal_joki.presentation.admin.calendar.statistics import router as calendar_stats_router
from app.portal_joki.presentation.admin.calendar.week_view import router as calendar_week_router
from app.portal_joki.presentation.admin.dashboard.chart_queries import router as dashboard_chart_router
from app.portal_joki.presentation.admin.dashboard.latest_reviews import router as dashboard_latest_review_router
from app.portal_joki.presentation.admin.dashboard.queries import router as dashboard_data_router
from app.portal_joki.presentation.admin.dashboard.quick_stats import router as dashboard_quick_stats_router
from app.portal_joki.presentation.admin.dashboard.refresh import router as dashboard_refresh_router
from app.portal_joki.presentation.admin.dashboard.summary import router as dashboard_summary_router
from app.portal_joki.presentation.admin.dashboard.today import router as dashboard_today_router
from app.portal_joki.presentation.admin.dashboard.top_joki import router as dashboard_top_joki_router
from app.portal_joki.presentation.admin.dashboard.upload_summary import router as dashboard_uploads_router
from app.portal_joki.presentation.admin.holidays.android_api import router as holiday_commands_router
from app.portal_joki.presentation.admin.holidays.queries import router as holiday_queries_router
from app.portal_joki.presentation.admin.master_joki.api_routes import router as master_joki_api_router
from app.portal_joki.presentation.admin.master_kloter.android_api import (
    create_kloter,
    router as kloter_mutations_router,
)
from app.portal_joki.presentation.admin.master_kloter.api_routes import (
    api_get_all as get_kloters,
    api_get_by_id as get_kloter,
    api_get_stats as get_kloter_stats,
)
from app.portal_joki.presentation.admin.notes.android_api import (
    create_catatan,
    router as notes_mutations_router,
)
from app.portal_joki.presentation.admin.notes.api_routes import api_get_by_date as get_notes
from app.portal_joki.presentation.admin.notes.export import router as notes_export_router
from app.portal_joki.presentation.admin.notifications.routes import router as notifications_router
from app.portal_joki.presentation.admin.recaps.api_routes import router as recaps_api_router
from app.portal_joki.presentation.admin.reports.comparison import router as report_comparison_router
from app.portal_joki.presentation.admin.reports.daily import router as report_daily_router
from app.portal_joki.presentation.admin.reports.date_range import router as report_range_router
from app.portal_joki.presentation.admin.reports.export import router as report_export_router
from app.portal_joki.presentation.admin.reports.monthly import router as report_monthly_router
from app.portal_joki.presentation.admin.reports.statistics import router as report_statistics_router
from app.portal_joki.presentation.admin.reports.trends import router as report_trends_router
from app.portal_joki.presentation.admin.reports.yearly import router as report_yearly_router
from app.portal_joki.presentation.admin.reviews.android_api import router as review_commands_router
from app.portal_joki.presentation.admin.reviews.queries import router as review_queries_router


router = APIRouter(
    prefix="/api/portal-joki/admin",
    tags=["Android Admin API"],
    dependencies=[Depends(require_admin)],
)

dashboard_router = APIRouter()
dashboard_router.include_router(dashboard_data_router)
dashboard_router.include_router(dashboard_summary_router)
dashboard_router.include_router(dashboard_today_router)
dashboard_router.include_router(dashboard_uploads_router)
dashboard_router.include_router(dashboard_top_joki_router)
dashboard_router.include_router(dashboard_latest_review_router)
dashboard_router.include_router(dashboard_quick_stats_router)
dashboard_router.include_router(dashboard_chart_router)
dashboard_router.include_router(dashboard_refresh_router)
router.include_router(dashboard_router, prefix="/dashboard")

# Reuse existing JSON read handlers so Web and Android share the same data.
kloter_router = APIRouter()
kloter_router.add_api_route("", get_kloters, methods=["GET"], name="android_admin_kloter_list")
kloter_router.add_api_route(
    "", create_kloter, methods=["POST"], status_code=201, name="android_admin_kloter_create"
)
kloter_router.add_api_route("/stats", get_kloter_stats, methods=["GET"], name="android_admin_kloter_stats")
kloter_router.add_api_route("/{kloter_id}", get_kloter, methods=["GET"], name="android_admin_kloter_detail")
kloter_router.include_router(kloter_mutations_router)
router.include_router(kloter_router, prefix="/kloter")

notes_router = APIRouter()
notes_router.add_api_route("", get_notes, methods=["GET"], name="android_admin_notes_list")
notes_router.add_api_route(
    "", create_catatan, methods=["POST"], status_code=201, name="android_admin_catatan_create"
)
notes_router.include_router(notes_mutations_router)
notes_router.include_router(notes_export_router)
router.include_router(notes_router, prefix="/catatan")

calendar_router = APIRouter()
calendar_router.include_router(calendar_day_router)
calendar_router.include_router(calendar_data_router)
calendar_router.include_router(calendar_week_router)
calendar_router.include_router(calendar_stats_router)
calendar_router.include_router(calendar_holiday_router)
router.include_router(calendar_router, prefix="/calendar")

holiday_router = APIRouter()
holiday_router.include_router(holiday_queries_router)
holiday_router.include_router(holiday_commands_router)
router.include_router(holiday_router, prefix="/holiday")

review_router = APIRouter()
review_router.include_router(review_queries_router)
review_router.include_router(review_commands_router)
router.include_router(review_router, prefix="/review")

reports_router = APIRouter()
reports_router.include_router(report_daily_router)
reports_router.include_router(report_monthly_router)
reports_router.include_router(report_statistics_router)
reports_router.include_router(report_trends_router)
reports_router.include_router(report_yearly_router)
reports_router.include_router(report_comparison_router)
reports_router.include_router(report_range_router)
reports_router.include_router(report_export_router)
router.include_router(reports_router, prefix="/laporan")

router.include_router(master_joki_api_router, prefix="/joki")
router.include_router(recaps_api_router, prefix="/rekap")

# This router already defines /notifications and checks role/CSRF itself.
router.include_router(notifications_router)
