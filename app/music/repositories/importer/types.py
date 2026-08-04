from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.music.repositories.songs.types import SongStatus


@dataclass(slots=True)
class ImportItem:
    artist_id: int
    title: str
    status: SongStatus
    release_date: date | None = None
    song_id: int | None = None
