# app/music/routers/songs/crud.py

from __future__ import annotations

from fastapi import APIRouter

from app.music.repositories.songs.types import (
    CreateSong,
    UpdateSong,
)
from app.music.services.songs.service import (
    SongService,
)

router = APIRouter()

# ==========================================================
# CREATE
# ==========================================================

@router.post("/")
def create(
    payload: CreateSong,
):
    """
    Create song.
    """

    return SongService.create(
        payload,
    )


# ==========================================================
# DETAIL
# ==========================================================

@router.get("/{song_id}")
def detail(
    song_id: int,
):
    """
    Get song detail.
    """

    return SongService.detail(
        song_id,
    )


# ==========================================================
# UPDATE
# ==========================================================

@router.put("/{song_id}")
def update(
    song_id: int,
    payload: UpdateSong,
):
    """
    Update song.
    """

    return SongService.update(
        song_id,
        payload,
    )


# ==========================================================
# DELETE
# ==========================================================

@router.delete("/{song_id}")
def delete(
    song_id: int,
):
    """
    Delete song.
    """

    return SongService.delete(
        song_id,
    )
