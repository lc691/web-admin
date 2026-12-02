"""
Songs Import Service
====================

Business logic untuk import lagu.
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
)

from .duplicate import (
    SongDuplicateService,
)
from .validator import (
    SongValidator,
)


class SongImportService:
    """
    Business logic untuk import songs.
    """

    # ==========================================================
    # IMPORT ONE
    # ==========================================================

    @classmethod
    def import_song(
        cls,
        data: CreateSong,
    ) -> bool:
        """
        Import single song.

        Returns
        -------
        True
            Song imported.

        False
            Duplicate song.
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

        if SongDuplicateService.exists(
            artist_id=data["artist_id"],
            title=data["title"],
        ):
            return False

        if SongDuplicateService.exists_isrc(data.get("isrc")):
            return False

        SongRepository.create(
            data,
        )

        return True

    # ==========================================================
    # IMPORT
    # ==========================================================

    @classmethod
    def import_songs(
        cls,
        songs: list[CreateSong],
    ) -> dict:
        """
        Import multiple songs.

        Returns
        -------
        {
            total,
            imported,
            skipped,
        }
        """

        imported = 0
        skipped = 0

        for song in songs:
            if cls.import_song(
                song,
            ):
                imported += 1
            else:
                skipped += 1

        return {
            "total": len(songs),
            "imported": imported,
            "skipped": skipped,
        }
