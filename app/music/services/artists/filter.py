"""
Artists Filter Service
======================

Business logic untuk filter Artists.

Service tidak mengandung query SQL.
"""

from __future__ import annotations

from app.music.repositories.artists.types import (
    ArtistFilters,
)


class ArtistFilterService:
    """
    Business logic untuk filter artists.
    """

    # ==========================================================
    # DEFAULT
    # ==========================================================

    @staticmethod
    def default() -> ArtistFilters:
        """
        Return default filters.
        """

        return {
            "keyword": None,
            "channel_id": None,
        }

    # ==========================================================
    # BUILD
    # ==========================================================

    @classmethod
    def filters(
        cls,
        *,
        keyword: str | None = None,
        channel_id: int | None = None,
    ) -> ArtistFilters:
        """
        Build filters.
        """

        filters = cls.default()

        filters["keyword"] = (
            keyword.strip()
            if keyword
            else None
        )

        filters["channel_id"] = channel_id

        return filters

    # ==========================================================
    # RESET
    # ==========================================================

    @classmethod
    def reset(
        cls,
    ) -> ArtistFilters:
        """
        Reset filters.
        """

        return cls.default()
