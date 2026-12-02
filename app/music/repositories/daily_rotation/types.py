"""Tipe data Daily Rotation."""
from typing import TypedDict, Optional, Any

class RotationSong(TypedDict, total=False):
    id: int
    title: str
    title_normalized: str
    artist_id: int
    artist: str
    status: Optional[str]
    youtube_url: Optional[str]
    channel_id: int
    channel: str

class RotationBatch(TypedDict, total=False):
    id: int
    batch_date: Any
    total_songs: int
    status: str
    created_at: Any
    completed_at: Any
