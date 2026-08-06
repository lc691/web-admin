"""
Artists Data Router
===================

Endpoint DataTables untuk feature Artists.
"""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.music.services.artists.service import ArtistService

router = APIRouter()


# ==========================================================
# DATATABLE
# ==========================================================

@router.get("/data")
def data(
    draw: int = Query(
        default=1,
    ),
    start: int = Query(
        default=0,
        ge=0,
    ),
    length: int = Query(
        default=25,
        ge=1,
        le=100,
    ),
    keyword: str | None = Query(
        default=None,
    ),
    channel_id: int | None = Query(
        default=None,
    ),
    order_column: int = Query(
        default=0,
        ge=0,
    ),
    order_dir: str = Query(
        default="desc",
        pattern="^(asc|desc)$",
    ),
):
    """
    Artists DataTables endpoint.
    """

    filters = ArtistService.filters(
        keyword=keyword,
        channel_id=channel_id,
    )

    return ArtistService.datatable(
        draw=draw,
        filters=filters,
        start=start,
        length=length,
        order_column=order_column,
        order_dir=order_dir,
    )
