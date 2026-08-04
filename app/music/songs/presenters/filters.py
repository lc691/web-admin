"""
Songs Filters Presenter
=======================
"""

from __future__ import annotations

from app.music.services.artists.service import (
    ArtistService,
)
from app.music.services.channels.service import (
    ChannelService,
)

from .constants import STATUS_OPTIONS


def build_filters(
    cursor,
) -> dict:
    """
    Build filters context.
    """

    return {
        "channels": ChannelService.options(
            cursor,
        ),
        "artists": ArtistService.options(
            cursor,
        ),
        "statuses": STATUS_OPTIONS,
    }
