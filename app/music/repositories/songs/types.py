"""
Songs Repository Types
======================

TypedDict definitions untuk feature Songs.
"""

from __future__ import annotations

from datetime import date
from datetime import datetime
from enum import Enum
from typing import Literal

from typing_extensions import TypedDict


# ==========================================================
# SONG STATUS
# ==========================================================

SongStatus = Literal[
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
]


class ImportMode(str, Enum):

    NORMAL = "normal"

    FULL = "full"

    RELEASE_DATE = "release_date"


# ==========================================================
# BULK REQUESTS
# ==========================================================

class BulkStatusRequest(TypedDict):
    """
    Bulk update status payload.
    """

    song_ids: list[int]
    status: SongStatus


class BulkArtistRequest(TypedDict):
    """
    Bulk update artist payload.
    """

    song_ids: list[int]
    artist_id: int


class BulkReleaseDateRequest(TypedDict):
    """
    Bulk update release date payload.
    """

    song_ids: list[int]
    release_date: date | None


class BulkDeleteRequest(TypedDict):
    """
    Bulk delete payload.
    """

    song_ids: list[int]


class BulkYouTubeUrlRequest(TypedDict):
    """
    Bulk update YouTube URL payload.
    """

    song_ids: list[int]
    youtube_url: str | None


# ==========================================================
# SONG
# ==========================================================

class SongRow(TypedDict):
    """
    Song list row.
    """

    id: int
    title: str

    artist_id: int
    artist: str

    channel_id: int
    channel: str

    status: SongStatus
    release_date: date | None

    youtube_url: str | None
    isrc: str | None


# ==========================================================
# SONG DETAIL
# ==========================================================

class SongDetail(TypedDict):
    """
    Song detail.
    """

    id: int

    title: str

    artist_id: int
    artist: str

    channel_id: int
    channel: str

    status: SongStatus
    release_date: date | None

    youtube_url: str | None
    isrc: str | None

    created_at: datetime
    updated_at: datetime | None


# ==========================================================
# CREATE SONG
# ==========================================================

class CreateSong(TypedDict):
    """
    Create song payload.
    """

    artist_id: int
    title: str
    status: SongStatus
    release_date: date | None
    youtube_url: str | None
    isrc: str | None


# ==========================================================
# UPDATE SONG
# ==========================================================

class UpdateSong(TypedDict):
    """
    Update song payload.
    """

    artist_id: int
    title: str
    status: SongStatus
    release_date: date | None
    youtube_url: str | None
    isrc: str | None


# ==========================================================
# SONG FILTERS
# ==========================================================

class DuplicateArtistFilter(str, Enum):
    DUPLICATE = "artist"
    UNIQUE = "clean"


class SongFilters(TypedDict, total=False):
    """
    Song search filters.
    """

    keyword: str | None

    channel_id: int | None
    artist_id: int | None

    status: SongStatus | None

    duplicate_artist: DuplicateArtistFilter | None
    duplicate_song: bool | None


# ==========================================================
# SONG LIST RESULT
# ==========================================================

class SongListResult(TypedDict):
    """
    DataTables result.
    """

    total: int
    filtered: int

    songs: list[SongRow]


# ==========================================================
# SONG STATISTICS
# ==========================================================

class SongStatistics(TypedDict):
    """
    Dashboard statistics.
    """

    total: int
    live: int
    review: int
    approved: int


# ==========================================================
# PUBLIC EXPORTS
# ==========================================================

__all__ = [
    "BulkArtistRequest",
    "BulkDeleteRequest",
    "BulkReleaseDateRequest",
    "BulkStatusRequest",
    "BulkYouTubeUrlRequest",
    "CreateSong",
    "SongDetail",
    "SongFilters",
    "SongListResult",
    "SongRow",
    "SongStatistics",
    "SongStatus",
    "UpdateSong",
]
