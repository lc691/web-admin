"""
Channel Create Page

Halaman untuk membuat channel baru.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.music.channels.presenter import ChannelPresenter
from app.core.templates import templates

router = APIRouter(tags=["Channels Pages"])


@router.get("/admin/channels/create", response_class=HTMLResponse)
async def create(
    request: Request,
):
    """
    Halaman tambah channel.
    """
    try:
        context = ChannelPresenter.create()
        context["request"] = request

        return templates.TemplateResponse(
            "music/channels/form.html",
            context,
        )
    except Exception as e:
        return templates.TemplateResponse(
            "errors/500.html",
            {
                "request": request,
                "error": str(e),
                "message": "Gagal memuat halaman tambah channel"
            },
            status_code=500,
        )
