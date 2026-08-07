from __future__ import annotations

from app.music.repositories.importer.repository import (
    ImportRepository,
)
from app.music.repositories.importer.types import (
    ParsedSong,
    ReleaseDateItem,
)
from app.music.repositories.songs.repository import (
    SongRepository,
)

from .result import ImportResult


class ReleaseDateService:
    """
    Update release date using imported text.

    Format:

        Title<TAB>Release Date
    """

    @staticmethod
    def update(
        cursor,
        songs: list[ParsedSong],
    ) -> ImportResult:

        # ======================================================
        # LOAD EXISTING SONGS
        # ======================================================

        existing = SongRepository.get_existing_title_map(
            cursor=cursor,
            titles=[
                song.title
                for song in songs
            ],
        )

        # ======================================================
        # BUILD UPDATE ITEMS
        # ======================================================

        items: list[ReleaseDateItem] = []

        result = ImportResult(
            total=len(songs),
        )

        for row, song in enumerate(
            songs,
            start=1,
        ):

            song_id = existing.get(
                song.title.casefold(),
            )

            if song_id is None:

                result.add_error(
                    row=row,
                    message=f"Song '{song.title}' not found.",
                )

                continue

            items.append(
                ReleaseDateItem(
                    song_id=song_id,
                    release_date=song.release_date,
                )
            )

        # ======================================================
        # SAVE
        # ======================================================

        result.updated = (
            ImportRepository.bulk_update_release_date(
                cursor=cursor,
                items=items,
            )
        )

        return result
