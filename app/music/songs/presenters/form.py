"""
Songs Form Presenter
====================

Presenter untuk halaman Create/Edit Song.
"""

from __future__ import annotations

from app.music.services.artists.service import (
    ArtistService,
)
from app.music.services.channels.service import (
    ChannelService,
)

from .constants import (
    STATUS_OPTIONS,
)


# ==========================================================
# FORM
# ==========================================================

def build_form(
    cursor,
) -> dict:
    """
    Build form context.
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


# ==========================================================
# EDIT FORM
# ==========================================================

def build_edit_form(
    *,
    cursor,
    song: dict,
) -> dict:
    """
    Build edit form context.
    """

    context = build_form(
        cursor,
    )

    context["song"] = song

    return context
