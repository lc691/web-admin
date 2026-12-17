"""JSON mutation API for Android Admin Catatan."""
from fastapi import APIRouter, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from app.core.csrf import require_csrf_token
from app.dependencies.auth import require_admin
from app.portal_joki.modules.notes.schemas import BulkDeleteCatatanRequest, CreateCatatanRequest
from app.portal_joki.modules.notes.service import CatatanNotFound, CatatanService
from app.utils.logger import log

router = APIRouter(tags=["Portal Joki Admin Catatan API"])

def _mutation_access(request: Request) -> None:
    require_admin(request)
    require_csrf_token(request, request.headers.get("X-CSRF-Token", ""))

async def create_catatan(request: Request, payload: CreateCatatanRequest):
    _mutation_access(request)
    try:
        catatan_id = CatatanService.create_from_assignment(payload.penugasan_id, payload.keterangan)
        return JSONResponse(
            status_code=201,
            content=jsonable_encoder({
                "success": True,
                "message": "Catatan berhasil dibuat.",
                "data": {"id": catatan_id, "penugasan_id": payload.penugasan_id},
            }),
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception:
        log.exception("Failed to create Catatan through Android Admin API")
        raise HTTPException(status_code=500, detail="Catatan gagal dibuat.")

@router.delete("/{catatan_id}", name="android_admin_catatan_delete")
async def delete_catatan(request: Request, catatan_id: int):
    _mutation_access(request)
    try:
        item = CatatanService.delete(catatan_id)
        return JSONResponse(jsonable_encoder({
            "success": True,
            "message": "Catatan berhasil dihapus.",
            "data": {"id": catatan_id, "tanggal": item.get("tanggal")},
        }))
    except CatatanNotFound:
        raise HTTPException(status_code=404, detail="Catatan tidak ditemukan.")
    except Exception:
        log.exception("Failed to delete Catatan through Android Admin API")
        raise HTTPException(status_code=500, detail="Catatan gagal dihapus.")

@router.post("/bulk-delete", name="android_admin_catatan_bulk_delete")
async def bulk_delete_catatan(request: Request, payload: BulkDeleteCatatanRequest):
    _mutation_access(request)
    ids = list(dict.fromkeys(payload.ids))
    try:
        result = CatatanService.bulk_delete(ids)
        return JSONResponse(jsonable_encoder({
            "success": True,
            "data": {"deleted": result["deleted"], "requested": result["requested"]},
        }))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        log.exception("Failed to bulk delete Catatan through Android Admin API")
        raise HTTPException(status_code=500, detail="Catatan gagal dihapus.")
