"""
Artists Delete Service
======================

Business logic untuk menghapus artist.
"""

from __future__ import annotations

from app.music.repositories.artists.bulk import (
    ArtistBulkRepository,
)
from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.artists.types import (
    ArtistDetail,
)

from .validator import (
    ArtistValidator,
)


class ArtistDeleteService:
    """
    Business logic untuk delete artist.
    """

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        artist_id: int,
    ) -> ArtistDetail:
        """
        Delete an artist.

        Workflow

        1. Validate request
        2. Validate artist exists
        3. Load artist
        4. Delete artist
        5. Return deleted artist
        """

        ArtistValidator.delete(
            artist_id,
        )

        if not ArtistRepository.exists(
            artist_id,
        ):
            raise ValueError(
                "Artist not found."
            )

        artist = ArtistRepository.detail(
            artist_id,
        )

        ArtistRepository.delete(
            artist_id,
        )

        return artist

    # ==========================================================
    # BULK DELETE
    # ==========================================================

    @classmethod
    def bulk(
        cls,
        artist_ids: list[int],
    ) -> int:
        """
        Delete multiple artists.

        Returns
            Number of deleted artists.
        """

        ArtistValidator.bulk(
            artist_ids,
        )

        return ArtistBulkRepository.delete(
            artist_ids,
        )
