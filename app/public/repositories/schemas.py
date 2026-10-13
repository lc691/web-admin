"""
Public Show Schemas
===================

Struktur data yang digunakan Public Website.
"""

from datetime import datetime
from typing import Optional, TypedDict


class ShowCard(TypedDict, total=False):
    id: int
    title: str
    sinopsis: Optional[str]
    thumbnail: Optional[str]
    thumbnail_url: Optional[str]
    thumbnail_display: Optional[str]
    genre: Optional[str]
    hashtags: Optional[str]
    is_adult: bool
    series_no: int
    is_completed: bool
    status_label: str
    status_class: str


class TrendingShow(ShowCard, total=False):
    show_id: int
    score: float
    total_plays: int
    last_played: Optional[datetime]
    rank: Optional[int]
