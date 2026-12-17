"""JSON adapter for Admin Master Joki."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.master_joki.schemas import (
    CreateJokiRequest,
    JokiStatusRequest,
    ResetJokiPasswordRequest,
    UpdateJokiRequest,
)
from app.portal_joki.modules.master_joki.service import (
    MasterJokiError,
    MasterJokiService,
)
from app.utils.logger import log


router = APIRouter(tags=["Portal Joki Admin Joki API"])


def _mutation_access(request: Request) -> None:
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))


def _raise_service_error(error: MasterJokiError) -> None:
    status_code = {
        "validation": 400,
        "password_invalid": 400,
        "conflict": 409,
        "not_found": 404,
        "operation_failed": 400,
    }.get(error.code, 400)
    raise HTTPException(
        status_code=status_code,
        detail={"message": error.message, "errors": error.errors},
    )


@router.get("", name="android_admin_joki_list")
async def list_joki(
    request: Request,
    q: Optional[str] = Query(None),
    status: str = Query("all"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
):
    require_admin(request)
    if status not in {"all", "active"}:
        raise HTTPException(status_code=400, detail="Status harus all atau active.")

    try:
        items = MasterJokiService.list(
            q=q,
            status=status,
            page=page,
            limit=limit,
        )
        return JSONResponse(
            jsonable_encoder({
                "success": True,
                "data": items,
                "pagination": {"page": page, "per_page": limit},
                "q": q or "",
                "status": status,
            })
        )
    except Exception:
        log.exception("Failed to load Android Admin Joki list")
        raise HTTPException(status_code=503, detail="Daftar Joki sementara tidak tersedia.")


@router.get("/{joki_id}", name="android_admin_joki_detail")
async def get_joki(request: Request, joki_id: int):
    require_admin(request)
    try:
        item = MasterJokiService.get(joki_id)
        return JSONResponse(jsonable_encoder({"success": True, "data": item}))
    except MasterJokiError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to load Android Admin Joki detail")
        raise HTTPException(status_code=503, detail="Data Joki sementara tidak tersedia.")


@router.post("", status_code=201, name="android_admin_joki_create")
async def create_joki(request: Request, payload: CreateJokiRequest):
    _mutation_access(request)
    try:
        item = MasterJokiService.create(
            kode=payload.kode,
            nama=payload.nama,
            password=payload.password,
            no_hp=payload.no_hp,
            keterangan=payload.keterangan,
            harga_per_judul=payload.harga_per_judul,
            max_absen=payload.max_absen,
        )
        return JSONResponse(
            status_code=201,
            content=jsonable_encoder({"success": True, "data": item}),
        )
    except MasterJokiError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to create Joki through Android Admin API")
        raise HTTPException(status_code=500, detail="Joki gagal dibuat.")


@router.patch("/{joki_id}", name="android_admin_joki_update")
async def update_joki(
    request: Request,
    joki_id: int,
    payload: UpdateJokiRequest,
):
    _mutation_access(request)
    try:
        item = MasterJokiService.update(
            joki_id,
            payload.model_dump(exclude_unset=True),
        )
        return JSONResponse(jsonable_encoder({"success": True, "data": item}))
    except MasterJokiError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to update Joki through Android Admin API")
        raise HTTPException(status_code=500, detail="Data Joki gagal diperbarui.")


@router.patch("/{joki_id}/status", name="android_admin_joki_status")
async def update_joki_status(
    request: Request,
    joki_id: int,
    payload: JokiStatusRequest,
):
    _mutation_access(request)
    try:
        item = MasterJokiService.set_status(joki_id, payload.aktif)
        return JSONResponse(jsonable_encoder({"success": True, "data": item}))
    except MasterJokiError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to update Joki status through Android Admin API")
        raise HTTPException(status_code=500, detail="Status Joki gagal diubah.")


@router.post("/{joki_id}/reset-password", name="android_admin_joki_reset_password")
async def reset_joki_password(
    request: Request,
    joki_id: int,
    payload: ResetJokiPasswordRequest,
):
    _mutation_access(request)
    try:
        result = MasterJokiService.reset_password(
            joki_id,
            (payload.new_password.strip() or None) if payload.new_password else None,
        )
        return JSONResponse(jsonable_encoder({
            "success": True,
            "message": result.get("message"),
            "data": result.get("user"),
            "generated": result.get("generated", False),
            "new_password": result.get("new_password"),
        }))
    except MasterJokiError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to reset Joki password through Android Admin API")
        raise HTTPException(status_code=500, detail="Password Joki gagal direset.")
