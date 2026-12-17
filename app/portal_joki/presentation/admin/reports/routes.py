"""Portal Joki - Admin Laporan Page Routes"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Request

from app.core.templates import templates
from app.dependencies.auth import require_admin
from app.portal_joki.modules.reports.service import (
    BulananService,
    HarianService,
    ReportsFeatureService,
    StatistikService,
)
from app.utils.logger import log
from app.portal_joki.presentation.admin.reports.constants import (
    DEFAULT_VIEW,
    VALID_VIEWS,
)
from app.portal_joki.presentation.admin.reports.helpers import (
    get_month_name,
    get_status_color,
    get_status_label,
    normalize_month,
    parse_date,
)

router = APIRouter()
