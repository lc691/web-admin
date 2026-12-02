"""Songs Data Router: DataTables dan pengambilan daftar penuh."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from app.music.repositories.songs.types import SongStatus, DuplicateArtistFilter
from app.music.services.songs.service import SongService

router = APIRouter()


def _build_filters(
    *, keyword: str | None, channel_id: int | None, artist_id: int | None,
    status: SongStatus | None, duplicate_artist: DuplicateArtistFilter | None,
):
    return SongService.filters(
        keyword=keyword, channel_id=channel_id, artist_id=artist_id,
        status=status, duplicate_artist=duplicate_artist,
    )


@router.get("/data")
def data(
    draw: int = Query(default=1),
    start: int = Query(default=0, ge=0),
    length: int = Query(default=25, ge=1, le=100),
    keyword: str | None = Query(default=None),
    channel_id: int | None = Query(default=None),
    artist_id: int | None = Query(default=None),
    status: SongStatus | None = Query(default=None),
    duplicate_artist: DuplicateArtistFilter | None = Query(default=None),
    order_column: int = Query(default=0, ge=0),
    order_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
):
    filters = _build_filters(
        keyword=keyword, channel_id=channel_id, artist_id=artist_id,
        status=status, duplicate_artist=duplicate_artist,
    )
    return SongService.datatable(
        draw=draw, filters=filters, start=start, length=length,
        order_column=order_column, order_dir=order_dir,
    )


@router.get("/copy-list")
def copy_list(
    channel_id: int = Query(..., gt=0),
    keyword: str | None = Query(default=None),
    artist_id: int | None = Query(default=None),
    status: SongStatus | None = Query(default=None),
    duplicate_artist: DuplicateArtistFilter | None = Query(default=None),
):
    """Mengembalikan semua lagu dari channel terpilih tanpa pagination."""
    filters = _build_filters(
        keyword=keyword, channel_id=channel_id, artist_id=artist_id,
        status=status, duplicate_artist=duplicate_artist,
    )
    songs = SongService.copy_list(filters=filters)
    return {
        "total": len(songs),
        "songs": [
            {
                "id": row.get("id"),
                "title": row.get("title"),
                "artist_name": row.get("artist_name"),
                "isrc": row.get("isrc"),
            }
            for row in songs
        ],
    }
