"""
Artists Form Presenter
======================

Presenter untuk halaman Create/Edit Artist.
"""

from __future__ import annotations

from app.music.services.channels.service import (
    ChannelService,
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
    }


# ==========================================================
# EDIT FORM
# ==========================================================

def build_edit_form(
    *,
    cursor,
    artist: dict,
) -> dict:
    """
    Build edit form context.
    """

    context = build_form(
        cursor,
    )

    context["artist"] = artist

    return context
