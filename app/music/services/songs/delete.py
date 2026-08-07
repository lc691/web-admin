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
        2. Load song
        3. Validate song exists
        4. Delete song
        5. Return deleted song
        """

        SongValidator.delete(
            song_id,
        )

        song = SongRepository.detail(
            song_id,
        )

        if song is None:
            raise ValueError(
                "Song not found."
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
