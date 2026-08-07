from __future__ import annotations

from datetime import date

from app.music.repositories.importer.types import (
    ImportMode,
    ParsedSong,
)
from app.music.repositories.songs.types import (
    SongStatus,
)


class ValidateService:
    """
    Validate parsed songs.
    """

    VALID_STATUS: set[SongStatus] = {
        "draft",
        "review",
        "approved",
        "scheduled",
        "unreleased",
        "released",
        "live",
        "topic",
        "take_down",
        "no_ads",
    }

    # ==========================================================
    # SONGS
    # ==========================================================

    @classmethod
    def songs(
        cls,
        *,
        mode: ImportMode,
        songs: list[ParsedSong],
    ) -> None:

        keys: set[tuple] = set()

        for row, song in enumerate(
            songs,
            start=1,
        ):

            cls.normalize(
                song,
            )

            cls.title(
                song.title,
                row,
            )

            cls.release_date(
                song.release_date,
                row,
            )

            if mode != ImportMode.RELEASE_DATE:

                cls.artist(
                    song.artist,
                    row,
                )

                cls.status(
                    song.status,
                    row,
                )

            cls.duplicate(
                mode=mode,
                artist=song.artist,
                title=song.title,
                keys=keys,
                row=row,
            )

    # ==========================================================
    # NORMALIZE
    # ==========================================================

    @staticmethod
    def normalize(
        song: ParsedSong,
    ) -> None:
        """
        Normalize values before validation.
        """

        song.title = song.title.strip()

        if song.artist is not None:
            song.artist = song.artist.strip()

        if song.status is not None:
            song.status = (
                song.status
                .strip()
                .casefold()
                .replace(
                    " ",
                    "_",
                )
            )

    # ==========================================================
    # TITLE
    # ==========================================================

    @staticmethod
    def title(
        title: str,
        row: int,
    ) -> None:

        if not title:
            raise ValueError(
                f"Baris {row}: Judul tidak boleh kosong."
            )

    # ==========================================================
    # ARTIST
    # ==========================================================

    @staticmethod
    def artist(
        artist: str | None,
        row: int,
    ) -> None:

        if not artist:
            raise ValueError(
                f"Baris {row}: Artist tidak boleh kosong."
            )

    # ==========================================================
    # STATUS
    # ==========================================================

    @classmethod
    def status(
        cls,
        status: SongStatus | None,
        row: int,
    ) -> None:

        if status not in cls.VALID_STATUS:
            raise ValueError(
                f"Baris {row}: Status '{status}' tidak valid."
            )

    # ==========================================================
    # RELEASE DATE
    # ==========================================================

    @staticmethod
    def release_date(
        release_date: date | None,
        row: int,
    ) -> None:

        if release_date is None:
            return

        if not isinstance(
            release_date,
            date,
        ):
            raise ValueError(
                f"Baris {row}: Release Date tidak valid."
            )

    # ==========================================================
    # DUPLICATE
    # ==========================================================

    @staticmethod
    def duplicate(
        *,
        mode: ImportMode,
        artist: str | None,
        title: str,
        keys: set[tuple],
        row: int,
    ) -> None:

        if mode == ImportMode.RELEASE_DATE:

            key = (
                title.casefold(),
            )

        else:

            key = (
                artist.casefold(),
                title.casefold(),
            )

        if key in keys:

            raise ValueError(
                f"Baris {row}: Data duplikat."
            )

        keys.add(
            key,
        )
