from __future__ import annotations

from psycopg2.extras import DictCursor

from app.music.repositories.importer.repository import (
    ImportRepository,
)
from app.music.repositories.importer.types import (
    ImportMode,
)
from app.music.repositories.songs.repository import (
    SongRepository,
)

from .artist import ArtistService
from .parse import ParseService
from .release_date import ReleaseDateService
from .result import ImportResult
from .validate import ValidateService


class ImportService:
    """
    Songs import service.
    """

    @classmethod
    def text(
        cls,
        cursor: DictCursor,
        channel_id: int,
        content: str,
    ) -> ImportResult:
        """
        Import songs from text.
        """

        # ======================================================
        # PARSE
        # ======================================================

        parsed = ParseService.text(
            content,
        )

        # ======================================================
        # VALIDATE
        # ======================================================

        ValidateService.songs(
            mode=parsed.mode,
            songs=parsed.songs,
        )

        # ======================================================
        # RELEASE DATE ONLY
        # ======================================================

        if parsed.mode == ImportMode.RELEASE_DATE:

            return ReleaseDateService.update(
                cursor=cursor,
                songs=parsed.songs,
            )

        # ======================================================
        # RESOLVE ARTISTS
        # ======================================================

        songs = ArtistService.resolve(
            cursor=cursor,
            channel_id=channel_id,
            songs=parsed.songs,
        )

        # ======================================================
        # LOAD EXISTING SONGS
        # ======================================================

        existing_map = SongRepository.get_existing_map(
            cursor=cursor,
            songs=songs,
        )

        insert_items: list = []

        update_items: list = []

        for song in songs:

            key = (
                song.artist_id,
                song.title.casefold(),
            )

            song_id = existing_map.get(
                key,
            )

            if song_id is None:

                insert_items.append(
                    song,
                )

                continue

            song.song_id = song_id

            update_items.append(
                song,
            )

        # ======================================================
        # SAVE
        # ======================================================

        inserted, updated = ImportRepository.bulk_upsert(
            cursor=cursor,
            insert_items=insert_items,
            update_items=update_items,
        )

        # ======================================================
        # RESULT
        # ======================================================

        return ImportResult(
            total=len(parsed.songs),
            inserted=inserted,
            updated=updated,
        )
