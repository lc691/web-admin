from __future__ import annotations
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from app.core.templates import templates

router = APIRouter(tags=["Auto Name Generator Pages"])


@router.get("/admin/auto-name-generator", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="music/auto_name_generator/index.html",
        context={"request": request},
    )
