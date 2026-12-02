"""
Channel Artists Page

Menampilkan daftar artist yang terafiliasi dengan channel tertentu.
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import get_dict_cursor_dep
from app.music.channels.presenters.artists_presenter import ChannelArtistsPresenter
from app.core.templates import templates

router = APIRouter(tags=["Channels Pages"])


@router.get("/admin/channels/{channel_id}/artists", response_class=HTMLResponse)
async def artists(
    request: Request,
    channel_id: int,
    db=Depends(get_dict_cursor_dep),
):
    """
    Halaman daftar artist pada channel.
    """
    cursor, _ = db

    context = ChannelArtistsPresenter.page(
        cursor,
        channel_id,
    )

    context["request"] = request

    return templates.TemplateResponse(
        "music/artists/index.html",
        context,
    )
