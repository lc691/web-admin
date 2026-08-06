"""
Artists Duplicate Service
=========================

Business logic untuk validasi artist duplikat.
"""

from __future__ import annotations

from app.music.repositories.artists.duplicate import (
    ArtistDuplicateRepository,
)


class ArtistDuplicateService:
    """
    Business logic untuk duplicate artists.
    """

    # ==========================================================
    # CHECK
    # ==========================================================

    @staticmethod
    def check(
        *,
        channel_id: int,
        name: str,
        exclude_artist_id: int | None = None,
    ) -> None:
        """
        Raise ValueError if duplicate exists.
        """

        if ArtistDuplicateService.exists(
            channel_id=channel_id,
            name=name,
            exclude_artist_id=exclude_artist_id,
        ):
            raise ValueError(
                "Artist already exists."
            )

    # ==========================================================
    # EXISTS
    # ==========================================================

    @staticmethod
    def exists(
        *,
        channel_id: int,
        name: str,
        exclude_artist_id: int | None = None,
    ) -> bool:
        """
        Return True if duplicate exists.
        """

        return ArtistDuplicateRepository.name_exists(
            channel_id=channel_id,
            name=name,
            exclude_artist_id=exclude_artist_id,
        )

    # ==========================================================
    # GET
    # ==========================================================

    @staticmethod
    def get(
        *,
        channel_id: int,
        name: str,
        exclude_artist_id: int | None = None,
    ) -> dict | None:
        """
        Return duplicate artist.
        """

        return ArtistDuplicateRepository.get(
            channel_id=channel_id,
            name=name,
            exclude_artist_id=exclude_artist_id,
        )
