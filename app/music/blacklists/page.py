"""
Channel Blacklist List Route

Halaman daftar channel yang di-blacklist.
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import get_dict_cursor_dep
from app.music.services.channels.blacklists import ChannelBlacklistService
from app.templates import templates

router = APIRouter(tags=["Channel Blacklists"])


@router.get("/blacklist", response_class=HTMLResponse)
async def list_blacklists(
    request: Request,
    db=Depends(get_dict_cursor_dep),
) -> HTMLResponse:
    """
    Halaman daftar channel yang di-blacklist.
    
    Args:
        request: FastAPI Request
        db: Database cursor
        
    Returns:
        HTML page
    """
    cursor, _ = db
    
    # Get blacklisted channels
    rows = ChannelBlacklistService.get_all(cursor)
    
    # Get available channels (not blacklisted)
    available_channels = ChannelBlacklistService.get_available_channels(cursor)
    
    return templates.TemplateResponse(
        "music/blacklist/list.html",
        {
            "request": request,
            "rows": rows,
            "channels": available_channels,
            "title": "Channel Blacklists",
            "subtitle": "Kelola daftar channel yang diblacklist",
        },
    )