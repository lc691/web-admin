"""JSON assignment API shared by Android and the existing Web alias."""

from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.assignments.schemas import (
    CreatePenugasanRequest,
    UpdatePenugasanRequest,
    UpdateStatusRequest,
)
from app.portal_joki.modules.assignments.service import AssignmentService
from app.portal_joki.presentation.admin.assignments.helpers import (
    get_status_color,
    get_status_label,
)
from app.utils.logger import log


router = APIRouter(tags=["Portal Joki Admin API"])



@router.get("", name="portal_joki_admin_penugasan_api")
async def penugasan_api(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[int] = Query(None, ge=0, le=3),
):
    """JSON daftar penugasan Admin untuk Web dan Android."""
    require_admin(request)
    try:
        result = AssignmentService.list_all(
            limit=limit,
            offset=(page - 1) * limit,
            status=status,
        )
        return JSONResponse(
            content=jsonable_encoder(result.to_dict()),
            status_code=200 if result.success else 500,
        )
    except Exception:
        log.exception("Failed to load Admin assignment API")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Daftar penugasan gagal dimuat.",
            },
        )


@router.post("", name="portal_joki_admin_penugasan_api_create")
async def create_penugasan_api(request: Request, payload: CreatePenugasanRequest):
    """Create an assignment for Android using the shared assignment service."""
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    deadline = payload.deadline or (payload.tanggal + timedelta(days=2))

    try:
        result = AssignmentService.create(
            tanggal=payload.tanggal,
            joki_id=payload.joki_id,
            kloter_id=payload.kloter_id,
            absen_awal=payload.absen_awal,
            absen_akhir=payload.absen_akhir,
            target_judul=payload.target_judul,
            instruksi=payload.instruksi,
            deadline=deadline,
            created_by=admin.get("username", "admin"),
        )

        if not result.success:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "message": result.message,
                    "errors": result.errors,
                },
            )

        return JSONResponse(
            status_code=201,
            content={
                "success": True,
                "message": result.message,
                "data": {"penugasan_id": result.penugasan_id},
            },
        )
    except Exception:
        log.exception("Failed to create assignment through Admin API")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Penugasan gagal dibuat. Periksa data dan coba kembali.",
            },
        )


@router.get("/{penugasan_id}", name="portal_joki_admin_penugasan_api_detail")
async def get_penugasan_api(request: Request, penugasan_id: int):
    require_admin(request)
    result = AssignmentService.detail(penugasan_id=penugasan_id)
    return JSONResponse(
        content=jsonable_encoder(result.to_dict()),
        status_code=200 if result.success else 404,
    )


@router.put("/{penugasan_id}", name="portal_joki_admin_penugasan_api_update")
async def update_penugasan_api(
    request: Request,
    penugasan_id: int,
    payload: UpdatePenugasanRequest,
):
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        result = AssignmentService.update(
            penugasan_id=penugasan_id,
            tanggal=payload.tanggal,
            joki_id=payload.joki_id,
            kloter_id=payload.kloter_id,
            absen_awal=payload.absen_awal,
            absen_akhir=payload.absen_akhir,
            target_judul=payload.target_judul,
            instruksi=payload.instruksi,
            deadline=payload.deadline,
            updated_by=admin.get("username", "admin"),
        )
        return JSONResponse(
            content=jsonable_encoder(result.to_dict()),
            status_code=200 if result.success else 400,
        )
    except Exception:
        log.exception("Failed to update assignment through Admin API")
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": "Penugasan gagal diperbarui."},
        )


@router.patch("/{penugasan_id}/status", name="portal_joki_admin_penugasan_api_status")
async def update_penugasan_status_api(
    request: Request,
    penugasan_id: int,
    payload: UpdateStatusRequest,
):
    admin = require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

    try:
        result = AssignmentService.update_status(
            penugasan_id=penugasan_id,
            status=payload.status,
            updated_by=admin.get("username", "admin"),
            force=True,
        )
        if not result.success:
            return JSONResponse(
                content=jsonable_encoder(result.to_dict()),
                status_code=400,
            )

        response_data = result.to_dict()
        response_data["status_label"] = get_status_label(result.status)
        response_data["status_color"] = get_status_color(result.status)
        return JSONResponse(
            content=jsonable_encoder(response_data),
            status_code=200,
        )
    except Exception:
        log.exception("Failed to update assignment status through Admin API")
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": "Status penugasan gagal diperbarui."},
        )
