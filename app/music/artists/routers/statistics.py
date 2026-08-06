from __future__ import annotations

from fastapi import APIRouter, Query

from app.music.services.artists.service import ArtistService

router = APIRouter()


# ==========================================================
# STATISTICS
# ==========================================================

@router.get("/statistics")
def statistics(
    keyword: str | None = Query(None),
    channel_id: int | None = Query(None),
):
    """
    Return artist statistics.
    """

    filters = ArtistService.filters(
        keyword=keyword,
        channel_id=channel_id,
    )

    return ArtistService.statistics(
        filters,
    )
