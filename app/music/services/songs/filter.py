"""
Songs Filter Service
====================

Business logic untuk filter Songs.

Service tidak mengandung query SQL.
"""

from __future__ import annotations

from app.music.repositories.songs.types import (
    SongFilters,
    SongStatus,
)


class SongFilterService:
    """
    Business logic untuk filter songs.
    """

    # ==========================================================
    # DEFAULT
    # ==========================================================

    @staticmethod
    def default() -> SongFilters:
        """
        Return default filters.
        """

        return {
            "keyword": None,
            "channel_id": None,
            "artist_id": None,
            "status": None,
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
        artist_id: int | None = None,
        status: SongStatus | None = None,
    ) -> SongFilters:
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
        filters["artist_id"] = artist_id
        filters["status"] = status

        return filters

    # ==========================================================
    # RESET
    # ==========================================================

    @classmethod
    def reset(
        cls,
    ) -> SongFilters:
        """
        Reset filters.
        """

        return cls.default()
