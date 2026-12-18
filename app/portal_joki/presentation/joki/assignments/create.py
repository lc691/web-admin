"""Legacy assignment creation alias, restricted to Admin and not router-registered."""

from datetime import datetime

from fastapi import APIRouter, Form, Request
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.assignments.service import AssignmentService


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
):
    # Hanya Admin yang boleh membuat penugasan.
    admin = require_admin(request)
    require_csrf_token(request, csrf_token)

    try:
        tanggal_date = datetime.strptime(tanggal, "%Y-%m-%d").date()
        deadline_date = (
            datetime.strptime(deadline, "%Y-%m-%d").date()
            if deadline
            else None
        )
    except (TypeError, ValueError):
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Format tanggal atau deadline harus YYYY-MM-DD.",
            },
        )

    result = AssignmentService.create(
        tanggal=tanggal_date,
        joki_id=joki_id,
        kloter_id=kloter_id,
        absen_awal=absen_awal,
        absen_akhir=absen_akhir,
        target_judul=target_judul,
        instruksi=instruksi,
        deadline=deadline_date,
        created_by=admin.get("username", "admin"),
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
