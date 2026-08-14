"""
Songs Data Router
=================

Endpoint DataTables untuk feature Songs.
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.music.repositories.songs.types import (
    SongStatus,
    DuplicateArtistFilter,
)

from app.music.services.songs.service import SongService

router = APIRouter()


# ==========================================================
# DATATABLE
# ==========================================================

@router.get("/data")
def data(
    draw: int = Query(default=1),
    start: int = Query(default=0, ge=0),
    length: int = Query(default=25, ge=1, le=100),

    keyword: str | None = Query(default=None),

    channel_id: int | None = Query(default=None),
    artist_id: int | None = Query(default=None),

    status: SongStatus | None = Query(default=None),

    duplicate_artist: DuplicateArtistFilter | None = Query(
        default=None,
    ),

    order_column: int = Query(default=0, ge=0),
    order_dir: str = Query(
        default="desc",
        pattern="^(asc|desc)$",
    ),
):
    """
    Songs DataTables endpoint.
    """

    filters = SongService.filters(
        keyword=keyword,
        channel_id=channel_id,
        artist_id=artist_id,
        status=status,
        duplicate_artist=duplicate_artist,
    )

    return SongService.datatable(
        draw=draw,
        filters=filters,
        start=start,
        length=length,
        order_column=order_column,
        order_dir=order_dir,
    )
