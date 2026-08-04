"""
Songs Statistics Service
========================

Business logic untuk statistik Songs.
"""

from __future__ import annotations

from app.music.repositories.songs.statistics import (
    SongStatisticsRepository,
)
from app.music.repositories.songs.types import (
    SongFilters,
    SongStatistics,
)

from .formatter import SongFormatter


class SongStatisticsService:
    """
    Business logic untuk statistik Songs.
    """

    # ==========================================================
    # GET
    # ==========================================================

    @classmethod
    def get(
        cls,
        filters: SongFilters | None = None,
    ) -> SongStatistics:
        """
        Return formatted statistics.
        """

        if filters is None:
            statistics = SongStatisticsRepository.all()
        else:
            statistics = SongStatisticsRepository.filtered(
                filters,
            )

        return SongFormatter.statistics(
            statistics,
        )

    # ==========================================================
    # FILTERED
    # ==========================================================

    @classmethod
    def filtered(
        cls,
        filters: SongFilters,
    ) -> SongStatistics:
        """
        Return filtered statistics.
        """

        return cls.get(
            filters,
        )

    # ==========================================================
    # DASHBOARD
    # ==========================================================

    @classmethod
    def dashboard(
        cls,
    ) -> dict:
        """
        Dashboard statistics.
        """

        return cls.get()

    # ==========================================================
    # SUMMARY
    # ==========================================================

    @classmethod
    def summary(
        cls,
    ) -> dict:
        """
        Summary statistics.
        """

        statistics = cls.get()

        return {
            "statistics": statistics,
            "has_live": statistics["live"] > 0,
            "has_review": statistics["review"] > 0,
            "has_approved": statistics["approved"] > 0,
            "has_take_down": statistics["take_down"] > 0,
            "has_topic": statistics["topic"] > 0,
            "has_no_ads": statistics["no_ads"] > 0,
        }
