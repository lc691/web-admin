from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.music.repositories.songs.types import SongStatus, ImportMode


@dataclass(slots=True)
class ParsedSong:
    """
    Raw song hasil parsing import.
    """
    title: str

    artist: str | None = None

    status: SongStatus | None = None

    release_date: date | None = None

    # URL YouTube opsional dari data importer.
    youtube_url: str | None = None


@dataclass(slots=True)
class ImportItem:
    """
    Song yang siap diproses ke repository.
    """

    artist_id: int

    title: str

    status: SongStatus

    release_date: date | None = None

    song_id: int | None = None

    # None berarti URL tidak diberikan; saat update URL lama dipertahankan.
    youtube_url: str | None = None


@dataclass(slots=True)
class ParsedResult:

    mode: ImportMode

    songs: list[ParsedSong]


@dataclass(slots=True)
class ReleaseDateItem:
    song_id: int
    release_date: date | None
