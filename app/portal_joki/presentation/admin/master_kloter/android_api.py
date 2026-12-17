"""JSON mutation adapter for Android Admin Master Kloter."""

from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.master_kloter.schemas import (
    BulkKloterDeleteRequest,
    BulkKloterStatusRequest,
    CreateKloterRequest,
    KloterStatusRequest,
    UpdateKloterRequest,
)
from app.portal_joki.modules.master_kloter.service import KloterError, KloterService
from app.utils.logger import log


router = APIRouter(tags=["Portal Joki Admin Kloter API"])


def _mutation_access(request: Request) -> None:
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))


def _raise_service_error(error: KloterError) -> None:
    status_code = {
        "validation": 400,
        "conflict": 409,
        "not_found": 404,
        "operation_failed": 500,
    }.get(error.code, 500)
    raise HTTPException(status_code=status_code, detail=error.message)


async def create_kloter(request: Request, payload: CreateKloterRequest):
    _mutation_access(request)
    try:
        item = KloterService.create(
            kode=payload.kode,
            nama=payload.nama,
            keterangan=payload.keterangan,
            urutan=payload.urutan,
            aktif=payload.aktif,
        )
        return JSONResponse(
            status_code=201,
            content=jsonable_encoder({"success": True, "data": item}),
        )
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to create Kloter through Android Admin API")
        raise HTTPException(status_code=500, detail="Kloter gagal dibuat.")


@router.put("/{kloter_id}", name="android_admin_kloter_update")
async def update_kloter(
    request: Request,
    kloter_id: int,
    payload: UpdateKloterRequest,
):
    _mutation_access(request)
    try:
        item = KloterService.update(
            kloter_id,
            kode=payload.kode,
            nama=payload.nama,
            keterangan=payload.keterangan,
            urutan=payload.urutan,
            aktif=payload.aktif,
        )
        return JSONResponse(jsonable_encoder({"success": True, "data": item}))
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to update Kloter through Android Admin API")
        raise HTTPException(status_code=500, detail="Kloter gagal diperbarui.")


@router.patch("/{kloter_id}/status", name="android_admin_kloter_status")
async def update_kloter_status(
    request: Request,
    kloter_id: int,
    payload: KloterStatusRequest,
):
    _mutation_access(request)
    try:
        item = KloterService.set_status(kloter_id, payload.aktif)
        return JSONResponse(jsonable_encoder({"success": True, "data": item}))
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to update Kloter status through Android Admin API")
        raise HTTPException(status_code=500, detail="Status Kloter gagal diubah.")


@router.post("/bulk-status", name="android_admin_kloter_bulk_status")
async def bulk_update_kloter_status(
    request: Request,
    payload: BulkKloterStatusRequest,
):
    _mutation_access(request)
    try:
        updated = KloterService.bulk_update_status(payload.ids, payload.aktif)
        return JSONResponse({
            "success": True,
            "data": {"updated": updated, "aktif": payload.aktif},
        })
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to update Kloter statuses through Android Admin API")
        raise HTTPException(status_code=500, detail="Status Kloter gagal diubah.")


@router.post("/bulk-delete", name="android_admin_kloter_bulk_delete")
async def bulk_delete_kloter(
    request: Request,
    payload: BulkKloterDeleteRequest,
):
    _mutation_access(request)
    try:
        result = KloterService.bulk_delete(payload.ids)
        return JSONResponse(
            {"success": not result["failed"], "data": result},
            status_code=207 if result["failed"] else 200,
        )
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to bulk delete Kloter through Android Admin API")
        raise HTTPException(status_code=500, detail="Kloter gagal dihapus.")


@router.delete("/{kloter_id}", name="android_admin_kloter_delete")
async def delete_kloter(request: Request, kloter_id: int):
    _mutation_access(request)
    try:
        deleted_id = KloterService.delete(kloter_id)
        return JSONResponse({"success": True, "data": {"id": deleted_id}})
    except KloterError as error:
        _raise_service_error(error)
    except Exception:
        log.exception("Failed to delete Kloter through Android Admin API")
        raise HTTPException(status_code=500, detail="Kloter tidak dapat dihapus.")
