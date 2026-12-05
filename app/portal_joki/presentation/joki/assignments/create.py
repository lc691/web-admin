"""Assignment creation endpoints retained from the supplied source.

This feature is kept for compatibility. The service must enforce that the
submitted joki_id matches the authenticated Joki if self-assignment is not
intended to be allowed by the business rules.
"""
from fastapi import APIRouter, Depends, Form
from fastapi.responses import JSONResponse

from app.dependencies.auth import get_current_joki
from app.portal_joki.services.assignments.create_service import CreateService

router = APIRouter()


@router.post("/create", name="portal_joki_penugasan_store")
async def create_penugasan(
    tanggal: str = Form(...),
    joki_id: int = Form(...),
    kloter_id: int = Form(...),
    absen_awal: int = Form(...),
    absen_akhir: int = Form(...),
    target_judul: int = Form(...),
    instruksi: str = Form(...),
    deadline: str | None = Form(None),
    user=Depends(get_current_joki),
):
    # Preserve original service contract; authorization policy should also be
    # enforced in CreateService to prevent forged joki_id submissions.
    if int(user["id"]) != int(joki_id):
        return JSONResponse(
            status_code=403,
            content={"success": False, "message": "Tidak boleh membuat penugasan untuk akun Joki lain."},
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
            content={"success": False, "message": result.message},
        )
    return JSONResponse({"success": True, "message": result.message})
