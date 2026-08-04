from __future__ import annotations

from app.music.repositories.songs.types import SongStatus

from .types import ParsedSong


class ValidateService:
    VALID_STATUS: set[SongStatus] = {
        "review",
        "approved",
        "live",
        "take_down",
        "topic",
        "no_ads",
    }

    @classmethod
    def songs(
        cls,
        songs: list[ParsedSong],
    ) -> None:
        titles: set[str] = set()

        for index, song in enumerate(songs, start=1):
            cls.title(song.title, index)
            cls.artist(song.artist, index)
            cls.status(song.status, index)
            cls.duplicate(song.title, titles, index)

    @staticmethod
    def title(
        title: str,
        row: int,
    ) -> None:
        if not title.strip():
            raise ValueError(
                f"Baris {row}: Judul tidak boleh kosong."
            )

    @staticmethod
    def artist(
        artist: str,
        row: int,
    ) -> None:
        if not artist.strip():
            raise ValueError(
                f"Baris {row}: Artist tidak boleh kosong."
            )

    @classmethod
    def status(
        cls,
        status: SongStatus,
        row: int,
    ) -> None:
        if status not in cls.VALID_STATUS:
            raise ValueError(
                f"Baris {row}: Status '{status}' tidak valid."
            )

    @staticmethod
    def duplicate(
        title: str,
        titles: set[str],
        row: int,
    ) -> None:
        key = title.casefold()

        if key in titles:
            raise ValueError(
                f"Baris {row}: Judul '{title}' duplikat."
            )

        titles.add(key)
