from __future__ import annotations

from datetime import date
from urllib.parse import urlparse

from app.music.repositories.importer.types import ImportMode, ParsedSong
from app.music.repositories.songs.types import SongStatus


class ValidateService:
    """Validate parsed songs."""

    VALID_STATUS: set[SongStatus] = {
        "draft", "review", "approved", "scheduled", "unreleased",
        "released", "live", "topic", "take_down", "no_ads",
    }

    @classmethod
    def songs(
        cls,
        *,
        mode: ImportMode,
        songs: list[ParsedSong],
    ) -> None:
        keys: set[tuple] = set()

        for row, song in enumerate(songs, start=1):
            cls.normalize(song)
            cls.title(song.title, row)
            cls.release_date(song.release_date, row)
            cls.youtube_url(song.youtube_url, row)

            if mode != ImportMode.RELEASE_DATE:
                cls.artist(song.artist, row)
                cls.status(song.status, row)

            cls.duplicate(
                mode=mode,
                artist=song.artist,
                title=song.title,
                keys=keys,
                row=row,
            )

    @staticmethod
    def normalize(song: ParsedSong) -> None:
        song.title = song.title.strip()
        if song.artist is not None:
            song.artist = song.artist.strip()
        if song.status is not None:
            song.status = song.status.strip().casefold().replace(" ", "_")
        if song.youtube_url is not None:
            song.youtube_url = song.youtube_url.strip() or None

    @staticmethod
    def title(title: str, row: int) -> None:
        if not title:
            raise ValueError(f"Baris {row}: Judul tidak boleh kosong.")

    @staticmethod
    def artist(artist: str | None, row: int) -> None:
        if not artist:
            raise ValueError(f"Baris {row}: Artist tidak boleh kosong.")

    @classmethod
    def status(cls, status: SongStatus | None, row: int) -> None:
        if status not in cls.VALID_STATUS:
            raise ValueError(f"Baris {row}: Status '{status}' tidak valid.")

    @staticmethod
    def release_date(release_date: date | None, row: int) -> None:
        if release_date is not None and not isinstance(release_date, date):
            raise ValueError(f"Baris {row}: Release Date tidak valid.")

    @staticmethod
    def youtube_url(value: str | None, row: int) -> None:
        if value is None:
            return

        try:
            parsed = urlparse(value if "://" in value else f"https://{value}")
            host = (parsed.hostname or "").casefold()
            if host not in {"youtube.com", "www.youtube.com", "m.youtube.com",
                            "music.youtube.com", "youtu.be", "www.youtu.be"}:
                raise ValueError

            path_parts = [part for part in parsed.path.split("/") if part]
            if host.endswith("youtu.be"):
                valid = bool(path_parts and path_parts[0])
            elif parsed.path == "/watch":
                valid = bool(parsed.query and any(
                    item.startswith("v=") and item[2:]
                    for item in parsed.query.split("&")
                ))
            elif path_parts and path_parts[0] in {"shorts", "embed", "live", "v"}:
                valid = len(path_parts) >= 2 and bool(path_parts[1])
            else:
                valid = False

            if not valid:
                raise ValueError
        except Exception as exc:
            raise ValueError(
                f"Baris {row}: URL YouTube tidak valid: {value!r}"
            ) from exc

    @staticmethod
    def duplicate(
        *,
        mode: ImportMode,
        artist: str | None,
        title: str,
        keys: set[tuple],
        row: int,
    ) -> None:
        key = (title.casefold(),) if mode == ImportMode.RELEASE_DATE else (
            artist.casefold(),
            title.casefold(),
        )
        if key in keys:
            raise ValueError(f"Baris {row}: Data duplikat.")
        keys.add(key)
