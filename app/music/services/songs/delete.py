"""
Songs Delete Service
====================

Business logic untuk menghapus lagu.
"""

from __future__ import annotations

from app.music.repositories.songs.bulk import (
    SongBulkRepository,
)
from app.music.repositories.songs.repository import (
    SongRepository,
)
from app.music.repositories.songs.types import (
    SongDetail,
)

from .validator import (
    SongValidator,
)


class SongDeleteService:
    """
    Business logic untuk delete song.
    """

    # ==========================================================
    # DELETE
    # ==========================================================

    @classmethod
    def delete(
        cls,
        song_id: int,
    ) -> SongDetail:
        """
        Delete a song.

        Workflow

        1. Validate request
        2. Validate song exists
        3. Load song
        4. Delete song
        5. Return deleted song
        """

        SongValidator.delete(
            song_id,
        )

        if not SongRepository.exists(
            song_id,
        ):
            raise ValueError(
                "Song not found."
            )

        song = SongRepository.detail(
            song_id,
        )

        SongRepository.delete(
            song_id,
        )

        return song

    # ==========================================================
    # BULK DELETE
    # ==========================================================

    @classmethod
    def bulk(
        cls,
        song_ids: list[int],
    ) -> int:
        """
        Delete multiple songs.

        Returns
            Number of deleted songs.
        """

        SongValidator.bulk(
            song_ids,
        )

        return SongBulkRepository.delete(
            song_ids,
        )
