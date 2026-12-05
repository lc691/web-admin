from typing import Optional

from fastapi import APIRouter, Request, Form

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.services.auth.password_service import PasswordService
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
        kode = kode.strip()
        nama = nama.strip()

        validation = PasswordService.validate(password)
        if not validation["valid"]:
            return redirect_joki(error="password")

        password_hash = PasswordService.hash(password)

        joki_id = AuthRepository.create({
            "kode": kode,
            "nama": nama,
            "password_hash": password_hash,
            "no_hp": no_hp,
            "keterangan": keterangan,
            "aktif": True,
            "harga_per_judul": harga_per_judul,
            "max_absen": max_absen,
        })

        if not joki_id:
            return redirect_joki(error="create")

        return redirect_joki(success="created")

    except Exception as e:
        log.exception(f"Gagal membuat joki: {e}")
        return redirect_joki(error="create")
