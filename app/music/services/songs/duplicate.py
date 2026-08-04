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

        if SongDuplicateRepository.title_exists(
            artist_id=artist_id,
            title=title,
            exclude_song_id=exclude_song_id,
        ):
            raise ValueError(
                "Song already exists."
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

    # ==========================================================
    # ALL
    # ==========================================================

    @staticmethod
    def all() -> list[dict]:
        """
        Return all duplicate songs.
        """

        return SongDuplicateRepository.all()
