"""Halaman rekap per Joki."""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.core.templates import templates
from app.portal_joki.repositories.recaps.recap_repository import RekapRepository

from app.portal_joki.presentation.admin.recaps.helpers import build_rekap_context, resolve_tanggal

router = APIRouter()


@router.get("/joki", response_class=HTMLResponse, name="portal_joki_admin_rekap_joki")
def rekap_joki(request: Request, tanggal: str | None = None):
    tanggal = resolve_tanggal(tanggal)
    context = build_rekap_context(
        tanggal=tanggal,
        title="Rekap Joki",
        data=RekapRepository.get_rekap_joki(tanggal=tanggal),
    )
    context["request"] = request
    return templates.TemplateResponse("portal_joki/admin/rekap/joki.html", context)
