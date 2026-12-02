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
# BULK UPDATE ISRC
# ==========================================================

@router.patch("/bulk/isrc")
def update_isrc(
    payload: dict,
):
    """
    Bulk update ISRC untuk lagu terpilih.

    Request JSON:
    {
        "song_ids": [1, 2, 3],
        "isrc": "USABC2612345"
    }

    Validasi format, normalisasi, dan pemeriksaan duplikat
    ditangani oleh SongService.
    """

    from fastapi import HTTPException

    song_ids = payload.get("song_ids")
    if not isinstance(song_ids, list) or not song_ids:
        raise HTTPException(
            status_code=422,
            detail="song_ids wajib berupa daftar ID lagu yang tidak kosong.",
        )

    if "isrc" not in payload:
        raise HTTPException(
            status_code=422,
            detail="Field isrc wajib disertakan. Gunakan null atau string kosong untuk menghapus ISRC.",
        )

    try:
        updated = SongService.bulk_update_isrc(
            song_ids,
            payload.get("isrc"),
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return {
        "updated": updated,
        "song_ids": song_ids,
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
