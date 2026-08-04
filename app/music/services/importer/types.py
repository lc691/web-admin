# app/music/services/import/types.py

from __future__ import annotations

from dataclasses import dataclass

from app.music.repositories.songs.types import SongStatus


@dataclass(slots=True)
class ParsedSong:
    title: str
    artist: str
    status: SongStatus


@dataclass(slots=True)
class ImportSong:
    artist_id: int
    title: str
    status: SongStatus
