# app/music/services/import/update.py

from __future__ import annotations

from psycopg2.extras import DictCursor

from app.music.repositories.importer.repository import ImportRepository

from .types import ImportSong


class UpdateService:
    @staticmethod
    def songs(
        cursor: DictCursor,
        songs: list[ImportSong],
    ) -> int:
        if not songs:
            return 0

        return ImportRepository.bulk_update(
            cursor=cursor,
            items=songs,
        )
