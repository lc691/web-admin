"""Holiday management page route."""

from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Query, Request

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.modules.holidays.service import (
    HolidayFeatureService as HolidayService,
)
from app.utils.logger import log

from app.portal_joki.presentation.admin.holidays.helpers import extract_rows, get_month_name


router = APIRouter()


@router.get("/", name="portal_joki_admin_holiday")
async def holiday_list(
    request: Request,
    year: Optional[int] = Query(None, ge=1, le=9999, description="Tahun"),
    month: Optional[int] = Query(None, description="Bulan"),
):
    """Render admin holiday list page."""
    log.info(f"Admin holiday list: year={year}, month={month}")

    admin = require_admin(request)
    now = date.today()
    year = now.year if year is None else year
    month = now.month if month is None else month

    if month < 1 or month > 12:
        month, year = now.month, now.year

    month_result = HolidayService.month(tahun=year, bulan=month)
    holidays = extract_rows(month_result.data) if month_result.success else []

    all_result = HolidayService.all(year=year)
    all_holidays = extract_rows(all_result.data) if all_result.success else []

    return templates.TemplateResponse(
        "portal_joki/admin/holiday/index.html",
        {
            "request": request,
            "title": "Kelola Hari Libur",
            "admin": admin,
            "year": year,
            "month": month,
            "month_name": get_month_name(month),
            "holidays": holidays,
            "all_holidays": all_holidays,
            "generated_at": datetime.now(),
        },
    )
