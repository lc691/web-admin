"""
Songs Create Service
====================

Business logic untuk membuat lagu baru.
"""

from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.songs.repository import (
    SongRepository,
)
from app.music.repositories.songs.types import (
    CreateSong,
    SongDetail,
)

from .duplicate import (
    SongDuplicateService,
)
from .validator import (
    SongValidator,
)


class SongCreateService:
    """
    Business logic untuk create song.
    """

    # ==========================================================
    # CREATE
    # ==========================================================

    @classmethod
    def create(
        cls,
        data: CreateSong,
    ) -> SongDetail:
        """
        Create new song.

        Workflow

        1. Validate payload
        2. Validate artist
        3. Check duplicate
        4. Insert song
        5. Return created song
        """

        SongValidator.create(
            data,
        )

        data = dict(data)
        data["isrc"] = SongValidator.normalize_isrc(data.get("isrc"))

        if not ArtistRepository.exists(
            data["artist_id"],
        ):
            raise ValueError(
                "Artist not found."
            )

        SongDuplicateService.check(
            artist_id=data["artist_id"],
            title=data["title"],
        )
        SongDuplicateService.check_isrc(data.get("isrc"))

        song_id = SongRepository.create(
            data,
        )

        return SongRepository.detail(
            song_id,
        )
