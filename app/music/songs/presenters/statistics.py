"""
Songs Statistics Presenter
==========================
"""

from __future__ import annotations

from app.music.services.songs.service import (
    SongService,
)

from .constants import STATISTIC_CARDS


def build_statistics() -> list[dict]:
    """
    Build statistics cards.
    """

    stats = SongService.statistics()

    return [
        {
            **card,
            "value": stats.get(
                card["key"],
                0,
            ),
        }
        for card in STATISTIC_CARDS
    ]
