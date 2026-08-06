"""
Songs Page
==========

HTML routes untuk feature Songs.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import get_dict_cursor_dep
from app.music.services.songs.service import SongService
from app.music.songs.presenter import SongPresenter
from app.templates import templates

router = APIRouter(
    tags=["Songs Pages"],
)


# ==========================================================
# RENDER
# ==========================================================

def render(
    *,
    request: Request,
    template: str,
    context: dict,
):
    """
    Render template.
    """

    return templates.TemplateResponse(
        request=request,
        name=template,
        context={
            "request": request,
            **context,
        },
    )


# ==========================================================
# INDEX
# ==========================================================

@router.get(
    "/songs",
    response_class=HTMLResponse,
)
def index(
    request: Request,
    db=Depends(get_dict_cursor_dep),
):
    cursor, _ = db

    return render(
        request=request,
        template="music/songs/index.html",
        context=SongPresenter.index(
            cursor,
        ),
    )


# ==========================================================
# YOUTUBE GENERATOR
# ==========================================================

@router.get(
    "/songs/youtube-generator",
    response_class=HTMLResponse,
)
def youtube_generator(
    request: Request,
):
    return render(
        request=request,
        template="/music/songs/generate.html",
        context={},
    )

# ==========================================================
# DETAIL
# ==========================================================

@router.get(
    "/songs/{song_id}",
    response_class=HTMLResponse,
)
def detail(
    request: Request,
    song_id: int,
):
    return render(
        request=request,
        template="music/songs/detail.html",
        context=SongPresenter.detail(
            SongService.get(
                song_id,
            ),
        ),
    )


# ==========================================================
# DASHBOARD
# ==========================================================

@router.get(
    "/songs/dashboard",
    response_class=HTMLResponse,
)
def dashboard(
    request: Request,
):
    return render(
        request=request,
        template="music/songs/dashboard.html",
        context=SongPresenter.dashboard(),
    )
