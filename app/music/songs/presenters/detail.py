"""
Songs Detail Presenter
======================

Presenter untuk halaman detail Song.
"""

from __future__ import annotations

from app.music.repositories.songs.types import (
    SongDetail,
)


# ==========================================================
# DETAIL
# ==========================================================

def build_detail(
    song: SongDetail,
) -> dict:
    """
    Build detail page context.
    """

    return {
        "song": song,
    }
