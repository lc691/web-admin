from __future__ import annotations

from app.music.repositories.artists.repository import (
    ArtistRepository,
)
from app.music.repositories.importer.types import (
    ImportItem,
    ParsedSong,
)


class ArtistService:

    @staticmethod
    def resolve(
        cursor,
        channel_id: int,
        songs: list[ParsedSong],
    ) -> list[ImportItem]:
        """
        Resolve artist names into artist IDs.

        Missing artists will be created automatically.
        """

        # ======================================================
        # UNIQUE ARTIST NAMES
        # ======================================================

        artist_names = sorted(
            {
                song.artist.casefold()
                for song in songs
                if song.artist
            }
        )

        # ======================================================
        # LOAD EXISTING ARTISTS (1 QUERY)
        # ======================================================

        artist_map = ArtistRepository.get_by_channel_names(
            cursor=cursor,
            channel_id=channel_id,
            names=artist_names,
        )

        # ======================================================
        # CREATE MISSING ARTISTS
        # ======================================================

        for song in songs:

            if not song.artist:
                continue

            key = song.artist.casefold()

            if key in artist_map:
                continue

            artist_id = ArtistRepository.create_with_cursor(
                cursor=cursor,
                channel_id=channel_id,
                name=song.artist,
            )

            artist_map[key] = artist_id

        # ======================================================
        # BUILD IMPORT ITEMS
        # ======================================================

        items: list[ImportItem] = []

        for song in songs:

            items.append(
                ImportItem(
                    artist_id=artist_map[
                        song.artist.casefold()
                    ],
                    title=song.title,
                    status=song.status,
                    release_date=song.release_date,
                )
            )

        return items
