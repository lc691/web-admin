from __future__ import annotations

from fastapi import APIRouter, Query

from app.music.repositories.songs.types import SongStatus
from app.music.services.songs.service import SongService

router = APIRouter()


@router.get("/statistics")
def statistics(
    keyword: str | None = Query(None),
    channel_id: int | None = Query(None),
    artist_id: int | None = Query(None),
    status: SongStatus | None = Query(None),
):
    """
    Return song statistics.
    """

    filters = SongService.filters(
        keyword=keyword,
        channel_id=channel_id,
        artist_id=artist_id,
        status=status,
    )

    return SongService.statistics(
        filters,
    )
