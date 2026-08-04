# app/music/services/import/artist.py

from __future__ import annotations

from app.music.repositories.artists.repository import ArtistRepository

from .types import ImportSong, ParsedSong


class ArtistService:

    @staticmethod
    def resolve(
        cursor,
        channel_id: int,
        songs: list[ParsedSong],
    ) -> list[ImportSong]:

        artist_map: dict[str, int] = {}

        result: list[ImportSong] = []

        for song in songs:
            key = song.artist.casefold()

            if key not in artist_map:
                artist = ArtistRepository.get_by_channel_and_name(
                    cursor=cursor,
                    channel_id=channel_id,
                    name=song.artist,
                )

                if artist is None:
                    artist_id = ArtistRepository.create(
                        cursor=cursor,
                        channel_id=channel_id,
                        name=song.artist,
                    )
                else:
                    artist_id = artist["id"]

                artist_map[key] = artist_id

            result.append(
                ImportSong(
                    artist_id=artist_map[key],
                    title=song.title,
                    status=song.status,
                )
            )

        return result
