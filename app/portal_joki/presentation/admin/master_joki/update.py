from typing import Optional

from fastapi import APIRouter, Request, Form

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.utils.logger import log
from app.portal_joki.presentation.admin.master_joki.helpers import redirect_joki

router = APIRouter()


@router.api_route(
    "/{joki_id}/update",
    methods=["POST", "PUT", "PATCH"],
    name="portal_joki_admin_joki_update",
)
async def update_joki(
    request: Request,
    joki_id: int,
    kode: str = Form(...),
    nama: str = Form(...),
    no_hp: Optional[str] = Form(None),
    keterangan: Optional[str] = Form(None),
    harga_per_judul: float = Form(180),
    max_absen: int = Form(4),
    aktif: bool = Form(False),
    csrf_token: str = Form(""),
):
    require_admin(request)
    if request.method == "POST":
        require_csrf_token(request, csrf_token)
    else:
        require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        kode = kode.strip().upper()
        if not kode:
            return redirect_joki(error="invalid_data")

        data = {
            "kode": kode,
            "nama": nama.strip(),
            "no_hp": no_hp,
            "keterangan": keterangan,
            "harga_per_judul": harga_per_judul,
            "max_absen": max_absen,
            "aktif": aktif,
        }

        success = AuthRepository.update_profile(joki_id, data)

        if success:
            return redirect_joki(success="updated")
        return redirect_joki(error="update_failed")

    except Exception as e:
        log.exception(f"Gagal mengubah joki {joki_id}: {e}")
        return redirect_joki(error="update")
