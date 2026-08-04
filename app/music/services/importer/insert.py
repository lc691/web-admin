# app/music/services/import/insert.py

from __future__ import annotations

from psycopg2.extras import DictCursor

from app.music.repositories.importer.repository import ImportRepository

from .types import ImportSong


class InsertService:
    @staticmethod
    def songs(
        cursor: DictCursor,
        songs: list[ImportSong],
    ) -> int:
        if not songs:
            return 0

        return ImportRepository.bulk_insert(
            cursor=cursor,
            items=songs,
        )
