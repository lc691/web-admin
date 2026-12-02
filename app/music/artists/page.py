"""
Artists Page
============

HTML routes untuk feature Artists.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import get_dict_cursor_dep
from app.music.artists.presenter import ArtistPresenter
from app.music.services.artists.service import ArtistService
from app.core.templates import templates

router = APIRouter(
    tags=["Artists Pages"],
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
    "/admin/artists",
    response_class=HTMLResponse,
)
def index(
    request: Request,
    db=Depends(get_dict_cursor_dep),
):
    cursor, _ = db

    return render(
        request=request,
        template="music/artists/index.html",
        context=ArtistPresenter.index(
            cursor,
        ),
    )


# ==========================================================
# DETAIL
# ==========================================================

@router.get(
    "/admin/artists/{artist_id}",
    response_class=HTMLResponse,
)
def detail(
    request: Request,
    artist_id: int,
):
    return render(
        request=request,
        template="music/artists/detail.html",
        context=ArtistPresenter.detail(
            ArtistService.detail(
                artist_id,
            ),
        ),
    )
