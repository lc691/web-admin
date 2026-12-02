"""
Songs Update Service
====================

Business logic untuk memperbarui lagu.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.songs.repository import (
    SongRepository,
)
from app.music.repositories.songs.types import (
    SongDetail,
    UpdateSong,
)

from .duplicate import (
    SongDuplicateService,
)
from .validator import (
    SongValidator,
)


class SongUpdateService:
    """
    Business logic untuk update song.
    """

    # ==========================================================
    # UPDATE
    # ==========================================================

    @classmethod
    def update(
        cls,
        song_id: int,
        data: UpdateSong,
    ) -> SongDetail:
        """
        Update song.

        Workflow

        1. Validate payload
        2. Validate song exists
        3. Validate artist exists
        4. Check duplicate title
        5. Update song
        6. Return updated song
        """

        SongValidator.update(
            song_id,
            data,
        )

        data = dict(data)
        data["isrc"] = SongValidator.normalize_isrc(data.get("isrc"))

        if not SongRepository.exists(
            song_id,
        ):
            raise ValueError(
                "Song not found."
            )

        if not ArtistRepository.exists(
            data["artist_id"],
        ):
            raise ValueError(
                "Artist not found."
            )

        SongDuplicateService.check(
            artist_id=data["artist_id"],
            title=data["title"],
            exclude_song_id=song_id,
        )
        SongDuplicateService.check_isrc(
            data.get("isrc"),
            exclude_song_id=song_id,
        )

        SongRepository.update(
            song_id,
            data,
        )

        return SongRepository.detail(
            song_id,
        )
