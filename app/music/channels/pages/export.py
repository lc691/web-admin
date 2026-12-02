"""
Channel Export Page

Halaman untuk export data channel ke berbagai format (CSV, Excel, dll).
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import get_dict_cursor_dep
from app.music.channels.presenter import ChannelPresenter
from app.core.templates import templates

router = APIRouter(tags=["Channels Pages"])


@router.get("/admin/channels/export", response_class=HTMLResponse)
async def export(
    request: Request,
    format: str = "csv",
    db=Depends(get_dict_cursor_dep),
):
    """
    Halaman export channel.
    """
    try:
        cursor, _ = db
        context = ChannelPresenter.export(cursor, format)
        context["request"] = request

        return templates.TemplateResponse(
            "music/channels/export.html",
            context,
        )
    except Exception as e:
        return templates.TemplateResponse(
            "errors/500.html",
            {
                "request": request,
                "error": str(e),
                "message": "Gagal memuat halaman export"
            },
            status_code=500,
        )
