"""
Channel Error Pages

Halaman error untuk module channel.
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.core.templates import templates

router = APIRouter(tags=["Channels Pages"])


@router.get("/admin/channels/error", response_class=HTMLResponse)
async def error_page(
    request: Request,
    message: str = "Terjadi kesalahan",
    status_code: int = 400,
):
    """
    Halaman error generic.
    """
    return templates.TemplateResponse(
        "errors/generic.html",
        {
            "request": request,
            "message": message,
            "status_code": status_code,
        },
        status_code=status_code,
    )


@router.get("/admin/channels/not-found", response_class=HTMLResponse)
async def not_found_page(
    request: Request,
    message: str = "Channel tidak ditemukan",
):
    """
    Halaman not found.
    """
    return templates.TemplateResponse(
        "errors/404.html",
        {
            "request": request,
            "message": message,
            "resource": "Channel",
        },
        status_code=404,
    )


@router.get("/admin/channels/forbidden", response_class=HTMLResponse)
async def forbidden_page(
    request: Request,
    message: str = "Anda tidak memiliki akses ke halaman ini",
):
    """
    Halaman forbidden.
    """
    return templates.TemplateResponse(
        "errors/403.html",
        {
            "request": request,
            "message": message,
        },
        status_code=403,
    )
