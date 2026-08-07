# app/music/routers/songs/bulk.py

from __future__ import annotations

from datetime import date

from fastapi import APIRouter

from app.music.repositories.songs.types import (
    BulkArtistRequest,
    BulkDeleteRequest,
    BulkReleaseDateRequest,
    BulkStatusRequest,
)

from app.music.services.songs.service import SongService

router = APIRouter()


# ==========================================================
# BULK UPDATE STATUS
# ==========================================================

@router.patch("/bulk/status")
def update_status(
    payload: BulkStatusRequest,
):
    """
    Bulk update song status.
    """

    return {
        "updated": SongService.bulk_update_status(
            payload["song_ids"],
            payload["status"],
        )
    }


# ==========================================================
# BULK UPDATE ARTIST
# ==========================================================

@router.patch("/bulk/artist")
def update_artist(
    payload: BulkArtistRequest,
):
    return {
        "updated": SongService.bulk_update_artist(
            payload["song_ids"],
            payload["artist_id"],
        )
    }


# ==========================================================
# BULK UPDATE RELEASE DATE
# ==========================================================

@router.patch("/bulk/release-date")
def update_release_date(
    payload: BulkReleaseDateRequest,
):
    return {
        "updated": SongService.bulk_update_release_date(
            payload["song_ids"],
            payload["release_date"],
        )
    }

# ==========================================================
# BULK DELETE
# ==========================================================

@router.delete("/bulk")
def delete(
    payload: BulkDeleteRequest,
):
    return {
        "deleted": SongService.bulk_delete(
            payload["song_ids"],
        )
    }
