"""Compatibility exports; implementation lives in modules.reports.statistics."""

from app.portal_joki.modules.reports.statistics import (
    StatistikResult,
    StatistikService,
    statistik_service,
)

__all__ = ["StatistikResult", "StatistikService", "statistik_service"]
