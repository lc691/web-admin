"""
Artist Detail Service
=====================

Business logic untuk mengambil detail artist.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.artists.types import (
    ArtistDetail,
)


class ArtistDetailService:
    """
    Business logic untuk detail artist.
    """

    # ==========================================================
    # GET
    # ==========================================================

    @staticmethod
    def get(
        artist_id: int,
    ) -> ArtistDetail:
        """
        Get artist by id.
        """

        artist = ArtistRepository.detail(
            artist_id,
        )

        if artist is None:
            raise ValueError(
                "Artist not found."
            )

        return artist
