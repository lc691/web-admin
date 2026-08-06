"""
Artists Repository Types
========================

TypedDict definitions untuk feature Artists.
"""

from __future__ import annotations

from datetime import datetime
from typing_extensions import TypedDict


# ==========================================================
# ARTIST ROW
# ==========================================================

class ArtistRow(TypedDict):
    """
    Artist list row.
    """

    id: int
    name: str

    channel_id: int
    channel_name: str
    channel_vermuk: bool

    song_count: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int

    created_at: datetime
    updated_at: datetime | None


# ==========================================================
# ARTIST DETAIL
# ==========================================================

class ArtistDetail(ArtistRow, total=False):
    """
    Artist detail.
    """

    songs: list[dict]
    status_breakdown: list[dict]


# ==========================================================
# CREATE ARTIST
# ==========================================================

class CreateArtist(TypedDict):
    """
    Create artist payload.
    """

    channel_id: int
    name: str


# ==========================================================
# UPDATE ARTIST
# ==========================================================

class UpdateArtist(TypedDict):
    """
    Update artist payload.
    """

    channel_id: int
    name: str


# ==========================================================
# FILTERS
# ==========================================================

class ArtistFilters(TypedDict, total=False):
    """
    Artist search filters.
    """

    keyword: str | None
    channel_id: int | None


# ==========================================================
# LIST RESULT
# ==========================================================

class ArtistListResult(TypedDict):
    """
    Artist search result.
    """

    total: int
    filtered: int
    artists: list[ArtistRow]


# ==========================================================
# STATISTICS
# ==========================================================

class ArtistStatistics(TypedDict):
    """
    Artist statistics.
    """

    total_artists: int
    total_songs: int
    active_channels: int


# ==========================================================
# EXPORTS
# ==========================================================

__all__ = [
    "ArtistRow",
    "ArtistDetail",
    "CreateArtist",
    "UpdateArtist",
    "ArtistFilters",
    "ArtistListResult",
    "ArtistStatistics",
]
