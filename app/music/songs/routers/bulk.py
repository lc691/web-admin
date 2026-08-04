# app/music/routers/songs/bulk.py

from __future__ import annotations

from datetime import date

from fastapi import APIRouter

from app.music.repositories.songs.types import SongStatus
from app.music.services.songs.service import SongService

router = APIRouter()


# ==========================================================
# BULK UPDATE STATUS
# ==========================================================

@router.patch("/bulk/status")
def update_status(
    song_ids: list[int],
    status: SongStatus,
):
    """
    Bulk update song status.
    """

    return {
        "updated": SongService.bulk_update_status(
            song_ids,
            status,
        )
    }


# ==========================================================
# BULK UPDATE ARTIST
# ==========================================================

@router.patch("/bulk/artist")
def update_artist(
    song_ids: list[int],
    artist_id: int,
):
    """
    Bulk move songs to another artist.
    """

    return {
        "updated": SongService.bulk_update_artist(
            song_ids,
            artist_id,
        )
    }


# ==========================================================
# BULK UPDATE RELEASE DATE
# ==========================================================

@router.patch("/bulk/release-date")
def update_release_date(
    song_ids: list[int],
    release_date: date | None,
):
    """
    Bulk update release date.
    """

    return {
        "updated": SongService.bulk_update_release_date(
            song_ids,
            release_date,
        )
    }


# ==========================================================
# BULK DELETE
# ==========================================================

@router.delete("/bulk")
def delete(
    song_ids: list[int],
):
    """
    Bulk delete songs.
    """

    return {
        "deleted": SongService.bulk_delete(
            song_ids,
        )
    }
