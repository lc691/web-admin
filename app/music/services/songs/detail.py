"""
Song Detail Service
===================

Business logic untuk mengambil detail lagu.
"""

from __future__ import annotations

from fastapi import HTTPException

from app.music.repositories.songs.repository import (
    SongRepository,
)
from app.music.repositories.songs.types import (
    SongDetail,
)


class SongDetailService:
    """
    Business logic untuk detail song.
    """

    # ==========================================================
    # GET
    # ==========================================================

    @staticmethod
    def detail(
        song_id: int,
    ) -> SongDetail:
        """
        Get song by id.
        """

        song = SongRepository.detail(
            song_id,
        )

        if song is None:
            raise HTTPException(
                status_code=404,
                detail="Song not found.",
            )

        return song
