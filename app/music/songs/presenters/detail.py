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
    return {
        "title": song["title"],
        "subtitle": f"{song['artist']} • {song['channel']}",
        "page": "songs",
        "view": "detail",
        "song": song,
    }
