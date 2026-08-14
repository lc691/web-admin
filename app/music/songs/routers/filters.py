from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from app.core.database import get_dict_cursor_dep
from app.music.repositories.songs.types import SongStatus
from app.music.services.artists.service import ArtistService
from app.music.services.channels.service import ChannelService
from app.music.services.songs.filter import SongFilterService

router = APIRouter()


@router.get("/filters")
def filters():
    return SongFilterService.default()


@router.get("/channels")
def channels(
    db=Depends(get_dict_cursor_dep),
):
    cursor, _ = db

    return ChannelService.options(
        cursor,
    )


@router.get("/artists")
def artists(
    channel_id: int | None = Query(None),
    db=Depends(get_dict_cursor_dep),
):
    cursor, _ = db

    if channel_id is None:
        return ArtistService.options(
            cursor,
        )

    return ArtistService.options_by_channel(
        cursor,
        channel_id,
    )


@router.get("/statuses")
def statuses():
    return [
        {
            "value": "draft",
            "label": "Draft",
        },
        {
            "value": "review",
            "label": "Review",
        },
        {
            "value": "approved",
            "label": "Approved",
        },
        {
            "value": "live",
            "label": "Live",
        },
        {
            "value": "take_down",
            "label": "Take Down",
        },
        {
            "value": "topic",
            "label": "Topic",
        },
        {
            "value": "no_ads",
            "label": "No Ads",
        },
    ]
