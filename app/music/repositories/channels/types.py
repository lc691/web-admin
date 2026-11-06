"""
Channels Repository Types - Complete Implementation
===================================================

TypedDict definitions untuk feature Channels dengan integrasi:
- Artists
- Songs
- Statistics
- Filters
- Bulk operations
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional, List, Dict, Any, Union
from typing_extensions import TypedDict


# ==========================================================
# CHANNEL STATUS
# ==========================================================

ChannelStatus = Literal[
    "active",      # memiliki minimal 1 artist
    "inactive",    # tidak memiliki artist
]


# ==========================================================
# CHANNEL ROW (Basic)
# ==========================================================

class ChannelRow(TypedDict):
    """
    Channel list row - data dasar untuk tabel.
    """
    id: int
    name: str
    email: Optional[str]
    vermuk: bool
    label: bool
    notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    total_artists: int
    total_songs: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int


# ==========================================================
# CHANNEL DETAIL (Lengkap)
# ==========================================================

class ChannelDetail(TypedDict, total=False):
    """
    Channel detail lengkap dengan semua informasi.
    """
    id: int
    name: str
    email: Optional[str]
    password: Optional[str]
    vermuk: bool
    label: bool
    notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    # Statistics
    total_artists: int
    total_songs: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int
    artists_with_songs: int
    artists_without_songs: int
    avg_songs_per_artist: float
    avg_artists_per_channel: float

    # Date ranges
    first_song_date: Optional[datetime]
    last_song_date: Optional[datetime]
    oldest_artist: Optional[datetime]
    newest_artist: Optional[datetime]

    # Breakdown
    status_breakdown: Optional[Dict[str, int]]
    artist_status_breakdown: Optional[Dict[str, int]]

    # Derived
    utilization_rate: float
    upload_rate: float
    pending_rate: float


# ==========================================================
# CREATE CHANNEL
# ==========================================================

class CreateChannel(TypedDict, total=False):
    """
    Create channel payload.
    """
    name: str
    email: Optional[str]
    password: Optional[str]
    vermuk: bool
    label: bool
    notes: Optional[str]


# ==========================================================
# UPDATE CHANNEL
# ==========================================================

class UpdateChannel(TypedDict, total=False):
    """
    Update channel payload - semua field optional.
    """
    name: Optional[str]
    email: Optional[str]
    password: Optional[str]
    vermuk: Optional[bool]
    label: Optional[bool]
    notes: Optional[str]


# ==========================================================
# CHANNEL FILTERS
# ==========================================================

class ChannelFilters(TypedDict, total=False):
    """
    Channel search filters lengkap.
    """
    keyword: Optional[str]
    vermuk: Optional[bool]
    label: Optional[bool]
    email: Optional[str]
    has_artists: Optional[bool]
    has_songs: Optional[bool]
    min_artists: Optional[int]
    max_artists: Optional[int]
    min_songs: Optional[int]
    max_songs: Optional[int]
    date_from: Optional[datetime]
    date_to: Optional[datetime]
    exclude_ids: Optional[List[int]]


# ==========================================================
# CHANNEL LIST RESULT
# ==========================================================

class ChannelListResult(TypedDict):
    """
    DataTables result.
    """
    total: int
    filtered: int
    channels: List[ChannelRow]


# ==========================================================
# CHANNEL STATISTICS
# ==========================================================

class ChannelStatistics(TypedDict):
    """
    Dashboard statistics lengkap.
    """
    total_channels: int
    total_vermuk: int
    total_label: int
    total_normal: int
    total_artists: int
    total_songs: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int
    channels_with_artists: int
    channels_with_songs: int
    artists_with_songs: int
    avg_artists_per_channel: float
    avg_songs_per_channel: float
    avg_songs_per_artist: float
    utilization_rate: float

    # Aggregations
    by_status: Dict[str, int]
    by_vermuk: Dict[bool, int]

    # Timestamps
    oldest_channel: Optional[datetime]
    newest_channel: Optional[datetime]
    oldest_song: Optional[datetime]
    newest_song: Optional[datetime]


# ==========================================================
# CHANNEL WITH ARTISTS
# ==========================================================

class ChannelWithArtists(TypedDict):
    """
    Channel dengan daftar artists.
    """
    id: int
    name: str
    email: Optional[str]
    vermuk: bool
    label: bool
    artists: List[Dict[str, Any]]
    artist_count: int
    total_songs: int


# ==========================================================
# CHANNEL WITH STATS
# ==========================================================

class ChannelWithStats(TypedDict):
    """
    Channel dengan statistik lengkap.
    """
    id: int
    name: str
    email: Optional[str]
    vermuk: bool
    label: bool
    notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    # Stats
    total_artists: int
    total_songs: int
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int
    artists_with_songs: int
    artists_without_songs: int
    avg_songs_per_artist: float
    utilization_rate: float

    # Status breakdown
    status_breakdown: Dict[str, int]


# ==========================================================
# BULK OPERATIONS
# ==========================================================

class BulkChannelDelete(TypedDict):
    """
    Bulk delete payload.
    """
    ids: List[int]
    validate_existence: bool


class BulkChannelUpdate(TypedDict):
    """
    Bulk update payload.
    """
    ids: List[int]
    vermuk: Optional[bool]
    label: Optional[bool]
    notes: Optional[str]


class BulkChannelResult(TypedDict):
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
# CHANNEL DUPLICATE CHECK
# ==========================================================

class ChannelDuplicateCheck(TypedDict):
    """
    Channel duplicate check result.
    """
    is_duplicate: bool
    existing_id: Optional[int]
    existing_name: Optional[str]
    name: str
    email: Optional[str]


# ==========================================================
# CHANNEL EXPORT
# ==========================================================

class ChannelExportRow(TypedDict):
    """
    Channel export row.
    """
    id: int
    name: str
    email: Optional[str]
    vermuk: bool
    label: bool
    notes: Optional[str]
    total_artists: int
    total_songs: int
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
# CHANNEL ACTIVITY
# ==========================================================

class ChannelActivity(TypedDict):
    """
    Channel activity score.
    """
    channel_id: int
    channel_name: str
    total_songs: int
    total_artists: int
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
# CHANNEL GROWTH
# ==========================================================

class ChannelGrowthData(TypedDict):
    """
    Channel growth data.
    """
    month_label: str
    month: datetime
    new_channels: int
    new_artists: int
    new_songs: int
    cumulative_channels: int
    cumulative_artists: int
    cumulative_songs: int


# ==========================================================
# CHANNEL COMPARISON
# ==========================================================

class ChannelComparison(TypedDict):
    """
    Channel comparison data.
    """
    channels: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    differences: Dict[str, Dict[str, Any]]


# ==========================================================
# HELPERS / UTILITY TYPES
# ==========================================================

class ChannelStatusInfo(TypedDict):
    """
    Channel status information for display.
    """
    value: str
    label: str
    color: str
    icon: str
    badge_class: str
    is_active: bool
    order: int


# ==========================================================
# CHANNEL VERMUK STATS
# ==========================================================

class ChannelVermukStats(TypedDict):
    """
    Channel Vermuk statistics.
    """
    total_vermuk: int
    total_normal: int
    total_channels: int
    vermuk_rate: float
    vermuk_channels: List[Dict[str, Any]]
    normal_channels: List[Dict[str, Any]]


# ==========================================================
# CHANNEL SONG STATISTICS
# ==========================================================

class ChannelSongStatistics(TypedDict):
    """
    Channel song statistics.
    """
    channel_id: int
    channel_name: str
    total_songs: int
    by_status: Dict[str, int]
    by_artist: Dict[int, int]
    total_artists: int
    avg_songs_per_artist: float
    uploaded_songs: int
    pending_songs: int
    takedown_songs: int


# ==========================================================
# PUBLIC EXPORTS
# ==========================================================

__all__ = [
    # Status
    'ChannelStatus',

    # Core Types
    'ChannelRow',
    'ChannelDetail',
    'CreateChannel',
    'UpdateChannel',
    'ChannelFilters',
    'ChannelListResult',

    # Statistics
    'ChannelStatistics',
    'ChannelVermukStats',
    'ChannelSongStatistics',
    'ChannelActivity',
    'ChannelGrowthData',

    # With Relations
    'ChannelWithArtists',
    'ChannelWithStats',

    # Bulk Operations
    'BulkChannelDelete',
    'BulkChannelUpdate',
    'BulkChannelResult',

    # Utilities
    'ChannelDuplicateCheck',
    'ChannelExportRow',
    'DataTableResponse',
    'ChannelStatusInfo',
    'ChannelComparison',
]
