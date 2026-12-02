"""
Songs Bulk Service
==================

Business logic untuk operasi massal Songs.
"""

from __future__ import annotations

from datetime import date

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.songs.bulk import (
    SongBulkRepository,
)
from app.music.repositories.songs.types import (
    SongStatus,
)

from .validator import (
    SongValidator,
)


class SongBulkService:
    """
    Business logic untuk operasi bulk songs.
    """

    # ==========================================================
    # UPDATE STATUS
    # ==========================================================

    @classmethod
    def update_status(
        cls,
        song_ids: list[int],
        status: SongStatus,
    ) -> int:
        """
        Update status for multiple songs.
        """

        SongValidator.bulk(
            song_ids,
        )

        SongValidator.status(
            status,
        )

        return SongBulkRepository.update_status(
            song_ids,
            status,
        )

    # ==========================================================
    # UPDATE ARTIST
    # ==========================================================

    @classmethod
    def update_artist(
        cls,
        song_ids: list[int],
        artist_id: int,
    ) -> int:
        """
        Move multiple songs to another artist.
        """

        SongValidator.bulk(
            song_ids,
        )

        SongValidator.artist_id(
            artist_id,
        )

        if not ArtistRepository.exists(
            artist_id,
        ):
            raise ValueError(
                "Artist not found."
            )

        return SongBulkRepository.update_artist(
            song_ids,
            artist_id,
        )

    # ==========================================================
    # UPDATE RELEASE DATE
    # ==========================================================

    @classmethod
    def update_release_date(
        cls,
        song_ids: list[int],
        release_date: date | None,
    ) -> int:
        """
        Update release date for multiple songs.
        """

        SongValidator.bulk(
            song_ids,
        )

        return SongBulkRepository.update_release_date(
            song_ids,
            release_date,
        )

    # ==========================================================
    # UPDATE ISRC
    # ==========================================================

    @classmethod
    def update_isrc(
        cls,
        song_ids: list[int],
        isrc: str | None,
    ) -> int:
        """Update ISRC for multiple songs after validation."""
        SongValidator.bulk(song_ids)
        normalized = SongValidator.normalize_isrc(isrc)
        return SongBulkRepository.update_isrc(song_ids, normalized)

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        song_ids: list[int],
    ) -> int:
        """
        Delete multiple songs.
        """

        SongValidator.bulk(
            song_ids,
        )

        return SongBulkRepository.delete(
            song_ids,
        )
