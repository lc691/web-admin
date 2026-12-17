from typing import Optional

from fastapi import APIRouter, Form, Request

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.master_joki.service import (
    MasterJokiError,
    MasterJokiService,
)
from app.utils.logger import log
from app.portal_joki.presentation.admin.master_joki.helpers import redirect_joki


router = APIRouter()


@router.post("/{joki_id}/update", name="portal_joki_admin_joki_update")
@router.put("/{joki_id}/update", name="portal_joki_admin_joki_update_put")
@router.patch("/{joki_id}/update", name="portal_joki_admin_joki_update_patch")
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
        MasterJokiService.update(
            joki_id,
            {
                "kode": kode,
                "nama": nama,
                "no_hp": no_hp,
                "keterangan": keterangan,
                "harga_per_judul": harga_per_judul,
                "max_absen": max_absen,
                "aktif": aktif,
            },
        )
        return redirect_joki(success="updated")
    except MasterJokiError as exc:
        return redirect_joki(
            error="invalid_data" if exc.code == "validation" else "update_failed"
        )
    except Exception as exc:
        log.exception("Gagal mengubah joki %s: %s", joki_id, exc)
        return redirect_joki(error="update")
