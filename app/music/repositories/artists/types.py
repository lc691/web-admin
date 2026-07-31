"""
Artists Repository Types - Complete Implementation
==================================================

TypedDict definitions untuk feature Artists dengan integrasi:
- Channels
- Songs
- Statistics
- Filters
- Bulk operations
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Literal, Optional, List, Dict, Any, Union
from typing_extensions import TypedDict


# ==========================================================
# ARTIST STATUS (derived from songs)
# ==========================================================

ArtistStatus = Literal[
    "active",      # memiliki minimal 1 song
    "inactive",    # tidak memiliki song
]


# ==========================================================
# ARTIST ROW (Basic)
# ==========================================================

class ArtistRow(TypedDict):
    """
    Artist list row - data dasar untuk tabel.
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
    updated_at: Optional[datetime]


# ==========================================================
# ARTIST DETAIL (Lengkap)
# ==========================================================

class ArtistDetail(TypedDict, total=False):
    """
    Artist detail lengkap dengan semua informasi.
    """
    id: int
    name: str
    channel_id: int
    channel_name: str
    channel_vermuk: bool
    
    # Song statistics
    song_count: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int
    
    # Date ranges
    first_song_date: Optional[datetime]
    last_song_date: Optional[datetime]
    
    # Derived metrics
    upload_rate: float
    pending_rate: float
    days_active: int
    songs_per_day: float
    
    # Timestamps
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Additional info
    status_breakdown: Optional[List[Dict[str, Any]]]
    songs: Optional[List[Dict[str, Any]]]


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

class UpdateArtist(TypedDict, total=False):
    """
    Update artist payload - semua field optional.
    """
    channel_id: Optional[int]
    name: Optional[str]


# ==========================================================
# ARTIST FILTERS
# ==========================================================

class ArtistFilters(TypedDict, total=False):
    """
    Artist search filters lengkap.
    """
    keyword: Optional[str]
    channel_id: Optional[int]
    has_songs: Optional[bool]
    status: Optional[str]
    min_songs: Optional[int]
    max_songs: Optional[int]
    date_from: Optional[datetime]
    date_to: Optional[datetime]
    exclude_ids: Optional[List[int]]


# ==========================================================
# ARTIST LIST RESULT
# ==========================================================

class ArtistListResult(TypedDict):
    """
    DataTables result.
    """
    total: int
    filtered: int
    artists: List[ArtistRow]


# ==========================================================
# ARTIST STATISTICS
# ==========================================================

class ArtistStatistics(TypedDict):
    """
    Dashboard statistics lengkap.
    """
    total_artists: int
    total_songs: int
    active_channels: int
    artists_with_songs: int
    artists_without_songs: int
    avg_songs_per_artist: float
    
    # Aggregations
    by_channel: Dict[int, int]
    by_status: Dict[str, int]


# ==========================================================
# ARTIST WITH SONGS
# ==========================================================

class ArtistWithSongs(TypedDict):
    """
    Artist dengan daftar lagu.
    """
    id: int
    name: str
    channel_id: int
    channel_name: str
    songs: List[Dict[str, Any]]
    song_count: int


# ==========================================================
# ARTIST WITH CHANNEL
# ==========================================================

class ArtistWithChannel(TypedDict):
    """
    Artist dengan informasi channel.
    """
    id: int
    name: str
    channel_id: int
    channel_name: str
    channel_vermuk: bool
    created_at: datetime
    updated_at: Optional[datetime]


# ==========================================================
# BULK OPERATIONS
# ==========================================================

class BulkArtistDelete(TypedDict):
    """
    Bulk delete payload.
    """
    ids: List[int]
    force: bool


class BulkArtistUpdate(TypedDict):
    """
    Bulk update payload.
    """
    ids: List[int]
    channel_id: Optional[int]
    name: Optional[str]


class BulkArtistResult(TypedDict):
    """
    Bulk operation result.
    """
    success: bool
    total: int
    updated: int
    failed: int
    failed_ids: List[int]
    errors: List[Dict[str, Any]]
    details: Dict[str, Any]


# ==========================================================
# ARTIST DUPLICATE CHECK
# ==========================================================

class ArtistDuplicateCheck(TypedDict):
    """
    Artist duplicate check result.
    """
    is_duplicate: bool
    existing_id: Optional[int]
    existing_name: Optional[str]
    channel_id: int
    name: str


# ==========================================================
# ARTIST EXPORT
# ==========================================================

class ArtistExportRow(TypedDict):
    """
    Artist export row.
    """
    id: int
    name: str
    channel: str
    song_count: int
    uploaded_songs: int
    pending_songs: int
    created_at: str
    updated_at: Optional[str]


# ==========================================================
# DATATABLE RESPONSE
# ==========================================================

class DataTableResponse(TypedDict):
    """
    DataTable response format.
    """
    draw: int
    recordsTotal: int
    recordsFiltered: int
    data: List[Dict[str, Any]]


# ==========================================================
# STATUS STATISTICS
# ==========================================================

class ArtistStatusStatistics(TypedDict):
    """
    Status statistics per artist.
    """
    artist_id: int
    artist_name: str
    status: str
    count: int
    percentage: float


# ==========================================================
# CHANNEL ARTIST STATISTICS
# ==========================================================

class ChannelArtistStatistics(TypedDict):
    """
    Channel artist statistics.
    """
    channel_id: int
    channel_name: str
    total_artists: int
    artists_with_songs: int
    artists_without_songs: int
    total_songs: int
    avg_songs_per_artist: float
    by_status: Dict[str, int]


# ==========================================================
# ARTIST ACTIVITY
# ==========================================================

class ArtistActivity(TypedDict):
    """
    Artist activity score.
    """
    artist_id: int
    artist_name: str
    total_songs: int
    recent_songs: int
    recency_score: float
    consistency_score: float
    engagement_score: float
    growth_score: float
    overall_score: float
    level: str
    last_activity: Optional[datetime]
    avg_songs_per_month: float
    upload_rate: float


# ==========================================================
# HELPERS / UTILITY TYPES
# ==========================================================

class ArtistStatusInfo(TypedDict):
    """
    Artist status information for display.
    """
    value: str
    label: str
    color: str
    icon: str
    badge_class: str
    is_active: bool
    order: int


# ==========================================================
# PUBLIC EXPORTS
# ==========================================================

__all__ = [
    # Status
    "ArtistStatus",
    
    # Core Types
    "ArtistRow",
    "ArtistDetail",
    "CreateArtist",
    "UpdateArtist",
    "ArtistFilters",
    "ArtistListResult",
    
    # Statistics
    "ArtistStatistics",
    "ArtistStatusStatistics",
    "ChannelArtistStatistics",
    "ArtistActivity",
    
    # With Relations
    "ArtistWithSongs",
    "ArtistWithChannel",
    
    # Bulk Operations
    "BulkArtistDelete",
    "BulkArtistUpdate",
    "BulkArtistResult",
    
    # Utilities
    "ArtistDuplicateCheck",
    "ArtistExportRow",
    "DataTableResponse",
    "ArtistStatusInfo",
]