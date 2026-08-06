"""
Artists Detail Presenter
========================

Presenter untuk halaman detail Artist.
"""

from __future__ import annotations

from app.music.repositories.artists.types import (
    ArtistDetail,
)


# ==========================================================
# DETAIL
# ==========================================================

def build_detail(
    artist: ArtistDetail,
) -> dict:
    return {
        "title": artist["name"],
        "subtitle": artist["channel"],
        "page": "artists",
        "view": "detail",
        "artist": artist,
    }
