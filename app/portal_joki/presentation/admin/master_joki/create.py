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


@router.post("/create", name="portal_joki_admin_joki_create")
async def create_joki(
    request: Request,
    kode: str = Form(...),
    nama: str = Form(...),
    password: str = Form(...),
    no_hp: Optional[str] = Form(None),
    keterangan: Optional[str] = Form(None),
    harga_per_judul: float = Form(180),
    max_absen: int = Form(4),
    csrf_token: str = Form(""),
):
    require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        MasterJokiService.create(
            kode=kode,
            nama=nama,
            password=password,
            no_hp=no_hp,
            keterangan=keterangan,
            harga_per_judul=harga_per_judul,
            max_absen=max_absen,
        )
        return redirect_joki(success="created")
    except MasterJokiError as exc:
        return redirect_joki(
            error="password" if exc.code == "password_invalid" else "create"
        )
    except Exception as exc:
        log.exception("Gagal membuat joki: %s", exc)
        return redirect_joki(error="create")
