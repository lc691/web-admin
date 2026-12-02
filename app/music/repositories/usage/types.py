"""
Usage Types
===========

Shared type definitions untuk feature Usage.
"""

from __future__ import annotations

from typing import Literal, TypedDict

UsageMode = Literal[
    "normal",
    "clean",
    "blacklist",
    "topic",
    "no_ads",
]


class UsageSong(TypedDict):
    """Song inside export batch or replacement history."""

    song_id: int | None
    title: str
    youtube_url: str | None
    artist_name: str
    channel_name: str
    status: str
    order: int
    display_type: str
    refill_number: int
    is_active: bool
    is_latest_refill: bool
    replaced_at: str | None
    replacement_reason: str | None


class UsageBatch(TypedDict):
    """Export batch information."""

    id: int
    day: int
    mode: UsageMode
    target: int
    duplicate: int
    selected_unique: int
    channel_limit: int
    created_at: str | None
    completed_at: str | None


class UsageStatistics(TypedDict):
    """Usage statistics."""

    total_songs: int
    total_channels: int
    total_artists: int
    total_unique: int


class UsageResult(TypedDict):
    """Usage response."""

    batch: UsageBatch
    statistics: UsageStatistics
    songs: list[UsageSong]
