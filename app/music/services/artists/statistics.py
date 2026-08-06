"""
Artists Statistics Service
==========================

Business logic untuk statistik Artists.
"""

from __future__ import annotations

from app.music.repositories.artists.statistics import (
    ArtistStatisticsRepository,
)
from app.music.repositories.artists.types import (
    ArtistFilters,
    ArtistStatistics,
)

from .formatter import ArtistFormatter


class ArtistStatisticsService:
    """
    Business logic untuk statistik Artists.
    """

    # ==========================================================
    # GET
    # ==========================================================

    @classmethod
    def get(
        cls,
        filters: ArtistFilters | None = None,
    ) -> ArtistStatistics:
        """
        Return formatted statistics.
        """

        if filters is None:
            statistics = ArtistStatisticsRepository.all()
        else:
            statistics = ArtistStatisticsRepository.filtered(
                filters,
            )

        return ArtistFormatter.statistics(
            statistics,
        )

    # ==========================================================
    # FILTERED
    # ==========================================================

    @classmethod
    def filtered(
        cls,
        filters: ArtistFilters,
    ) -> ArtistStatistics:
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
            "has_artists": statistics["total"] > 0,
            "has_songs": statistics["total_songs"] > 0,
            "has_artists_with_songs": statistics["with_songs"] > 0,
            "has_artists_without_songs": statistics["without_songs"] > 0,
        }
