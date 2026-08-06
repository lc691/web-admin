"""
Artists Filters Presenter
=========================
"""

from __future__ import annotations

from app.music.services.channels.service import (
    ChannelService,
)


# ==========================================================
# FILTERS
# ==========================================================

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
    }
