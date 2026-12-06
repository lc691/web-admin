"""Assignment creation endpoints retained from the supplied source."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import get_current_joki
from app.portal_joki.services.assignments.create_service import CreateService


router = APIRouter()


@router.post("/create", name="portal_joki_penugasan_store")
async def create_penugasan(
    request: Request,
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    absen_awal: int = Form(...),
    absen_akhir: int = Form(...),
    target_judul: int = Form(...),
    instruksi: str = Form(...),
    deadline: str | None = Form(None),
    csrf_token: str = Form(""),
    user=Depends(get_current_joki),
):
    # Validasi CSRF sebelum menjalankan proses bisnis.
    require_csrf_token(request, csrf_token)

    # Pastikan Joki hanya dapat membuat penugasan untuk akunnya sendiri.
    if int(user["id"]) != int(joki_id):
        return JSONResponse(
            status_code=403,
            content={
                "success": False,
                "message": "Tidak boleh membuat penugasan untuk akun Joki lain.",
            },
        )

    result = CreateService.execute(
        tanggal=tanggal,
        joki_id=joki_id,
        kloter_id=kloter_id,
        absen_awal=absen_awal,
        absen_akhir=absen_akhir,
        target_judul=target_judul,
        instruksi=instruksi,
        deadline=deadline,
        created_by=user["kode"],
    )

    if not result.success:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": result.message,
            },
        )

    return JSONResponse(
        {
            "success": True,
            "message": result.message,
        }
    )
