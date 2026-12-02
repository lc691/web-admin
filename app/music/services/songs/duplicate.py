"""
Songs Duplicate Service
=======================

Business logic untuk validasi lagu duplikat.
"""

from __future__ import annotations

from app.music.repositories.songs.duplicate import (
    SongDuplicateRepository,
)


class SongDuplicateService:
    """
    Business logic untuk duplicate songs.
    """

    # ==========================================================
    # CHECK
    # ==========================================================

    @staticmethod
    def check(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> None:
        """
        Raise ValueError if duplicate exists.
        """

        if SongDuplicateService.exists(
            artist_id=artist_id,
            title=title,
            exclude_song_id=exclude_song_id,
        ):
            raise ValueError(
                "Song already exists."
            )

    # ==========================================================
    # CHECK ISRC
    # ==========================================================

    @staticmethod
    def check_isrc(
        isrc: str | None,
        *,
        exclude_song_id: int | None = None,
    ) -> None:
        """Raise ValueError when an ISRC is already assigned to another song."""
        normalized = (isrc or "").strip().upper().replace("-", "").replace(" ", "")
        if not normalized:
            return

        if SongDuplicateRepository.isrc_exists(
            isrc=normalized,
            exclude_song_id=exclude_song_id,
        ):
            raise ValueError(f"ISRC {normalized} sudah digunakan oleh lagu lain.")

    @staticmethod
    def exists_isrc(
        isrc: str | None,
        *,
        exclude_song_id: int | None = None,
    ) -> bool:
        """Return whether a normalized ISRC is already assigned."""
        normalized = (isrc or "").strip().upper().replace("-", "").replace(" ", "")
        if not normalized:
            return False
        return SongDuplicateRepository.isrc_exists(
            isrc=normalized,
            exclude_song_id=exclude_song_id,
        )

    # ==========================================================
    # EXISTS
    # ==========================================================

    @staticmethod
    def exists(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> bool:
        """
        Return True if duplicate exists.
        """

        return SongDuplicateRepository.title_exists(
            artist_id=artist_id,
            title=title,
            exclude_song_id=exclude_song_id,
        )

    # ==========================================================
    # GET
    # ==========================================================

    @staticmethod
    def get(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> dict | None:
        """
        Return duplicate song.
        """

        return SongDuplicateRepository.get(
            artist_id=artist_id,
            title=title,
            exclude_song_id=exclude_song_id,
        )
