from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.database import get_dict_cursor_dep
from app.music.services.artists.filter import ArtistFilterService
from app.music.services.channels.service import ChannelService

router = APIRouter()


# ==========================================================
# FILTERS
# ==========================================================

@router.get("/filters")
def filters():
    """
    Default artist filters.
    """

    return ArtistFilterService.default()


# ==========================================================
# CHANNELS
# ==========================================================

@router.get("/channels")
def channels(
    db=Depends(get_dict_cursor_dep),
):
    """
    Channel options.
    """

    cursor, _ = db

    return ChannelService.options(
        cursor,
    )
