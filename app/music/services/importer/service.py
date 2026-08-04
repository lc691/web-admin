# app/music/services/import/service.py

from __future__ import annotations

from psycopg2.extras import DictCursor

from app.music.repositories.channels.repository import ChannelRepository
from app.music.repositories.songs.repository import SongRepository

from .artist import ArtistService
from .insert import InsertService
from .parse import ParseService
from .result import ImportResult
from .update import UpdateService
from .validate import ValidateService


class ImportService:

    @classmethod
    def text(
        cls,
        cursor: DictCursor,
        channel_id: int,
        content: str,
    ) -> ImportResult:
        channel = ChannelRepository.get_by_id(
            cursor,
            channel_id,
        )

        if channel is None:
            raise ValueError("Channel tidak ditemukan.")

        parsed = ParseService.text(content)

        ValidateService.songs(parsed)

        songs = ArtistService.resolve(
            cursor=cursor,
            channel_id=channel_id,
            songs=parsed,
        )

        insert_items = []
        update_items = []

        for song in songs:
            existing = SongRepository.get_by_artist_and_title(
                artist_id=song.artist_id,
                title=song.title,
            )

            if existing is None:
                insert_items.append(song)
            else:
                song.song_id = existing["id"]
                update_items.append(song)

        inserted = InsertService.songs(
            cursor=cursor,
            songs=insert_items,
        )

        updated = UpdateService.songs(
            cursor=cursor,
            songs=update_items,
        )

        return ImportResult(
            total=len(parsed),
            inserted=inserted,
            updated=updated,
        )
