"""Tipe internal service Daily Rotation."""
from typing import TypedDict, Optional

class SelectedSong(TypedDict, total=False):
    id: int
    title: str
    title_normalized: str
    artist: Optional[str]
    status: Optional[str]
    youtube_url: Optional[str]
    channel_id: int
    channel: str
