"""
Business logic untuk filter Songs.

Service tidak mengandung query SQL.
"""

from __future__ import annotations

from app.music.repositories.songs.types import (
    SongFilters,
    SongStatus,
    DuplicateArtistFilter,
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
            "duplicate_artist": None,
            "duplicate_song": None,
            "release_date": None,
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
        duplicate_artist: DuplicateArtistFilter | None = None,
        duplicate_song: bool | None = None,
        release_date=None,
    ) -> SongFilters:
        """
        Build filters.
        """

        filters = cls.default()


        if keyword:
            filters["keyword"] = keyword.strip()


        filters["channel_id"] = channel_id

        filters["artist_id"] = artist_id

        filters["status"] = status

        filters["duplicate_artist"] = duplicate_artist

        filters["duplicate_song"] = duplicate_song

        filters["release_date"] = release_date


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
