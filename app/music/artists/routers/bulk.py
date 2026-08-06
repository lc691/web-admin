from __future__ import annotations

from fastapi import APIRouter

from app.music.services.artists.service import ArtistService

router = APIRouter()


# ==========================================================
# BULK UPDATE CHANNEL
# ==========================================================

@router.patch("/bulk/channel")
def update_channel(
    artist_ids: list[int],
    channel_id: int,
):
    """
    Bulk move artists to another channel.
    """

    return {
        "updated": ArtistService.bulk_update_channel(
            artist_ids,
            channel_id,
        )
    }


# ==========================================================
# BULK DELETE
# ==========================================================

@router.delete("/bulk")
def delete(
    artist_ids: list[int],
):
    """
    Bulk delete artists.
    """

    return {
        "deleted": ArtistService.bulk_delete(
            artist_ids,
        )
    }
