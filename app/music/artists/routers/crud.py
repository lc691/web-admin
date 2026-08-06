from __future__ import annotations

from fastapi import APIRouter

from app.music.repositories.artists.types import (
    CreateArtist,
    UpdateArtist,
)
from app.music.services.artists.service import (
    ArtistService,
)

router = APIRouter()


# ==========================================================
# CREATE
# ==========================================================

@router.post("/")
def create(
    payload: CreateArtist,
):
    """
    Create artist.
    """

    return ArtistService.create(
        payload,
    )


# ==========================================================
# DETAIL
# ==========================================================

@router.get("/{artist_id}")
def detail(
    artist_id: int,
):
    """
    Get artist detail.
    """

    return ArtistService.detail(
        artist_id,
    )


# ==========================================================
# UPDATE
# ==========================================================

@router.put("/{artist_id}")
def update(
    artist_id: int,
    payload: UpdateArtist,
):
    """
    Update artist.
    """

    return ArtistService.update(
        artist_id,
        payload,
    )


# ==========================================================
# DELETE
# ==========================================================

@router.delete("/{artist_id}")
def delete(
    artist_id: int,
):
    """
    Delete artist.
    """

    return ArtistService.delete(
        artist_id,
    )
