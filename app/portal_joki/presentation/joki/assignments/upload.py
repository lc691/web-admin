"""Secure upload endpoint for Joki assignment results."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse

from app.core.csrf import require_csrf_token
from app.dependencies.auth import get_current_joki, get_current_joki_id
from app.portal_joki.modules.assignments.service import AssignmentService
from app.portal_joki.modules.uploads.service import (
    LEGACY_UPLOAD_DIR,
    MAX_FILE_SIZE,
    UPLOAD_DIR,
    UploadFeatureService,
    UploadValidationError,
    UnsupportedUploadFormat,
)

router = APIRouter()
android_router = APIRouter()


async def _read_limited(file: UploadFile) -> bytes:
    chunks = []
    total = 0
    while True:
        chunk = await file.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="Ukuran file maksimal 10 MB.")
        chunks.append(chunk)
    if total == 0:
        raise HTTPException(status_code=400, detail="File kosong.")
    return b"".join(chunks)


async def _process_upload(
    request: Request,
    penugasan_id: int,
    file: UploadFile,
    catatan: str,
    csrf_token: str,
    joki_id: int,
    user: dict,
):
    """Validate ownership and process an upload through the shared feature service."""
    try:
        submitted_token = csrf_token or request.headers.get("X-CSRF-Token", "")
        require_csrf_token(request, submitted_token)

        detail = AssignmentService.detail(penugasan_id=penugasan_id, joki_id=joki_id)
        if not detail.success:
            raise HTTPException(status_code=404, detail="Penugasan tidak ditemukan.")

        data = await _read_limited(file)
        try:
            return UploadFeatureService.store_upload(
                penugasan_id=penugasan_id,
                data=data,
                original_filename=file.filename,
                catatan=catatan,
                joki_id=joki_id,
                joki_name=str(user.get("nama") or "Joki"),
            )
        except UploadValidationError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    finally:
        await file.close()


@router.post("/{penugasan_id}/upload", name="portal_joki_penugasan_upload")
async def upload_penugasan_result(
    request: Request,
    penugasan_id: int,
    file: UploadFile = File(...),
    catatan: str = Form(""),
    csrf_token: str = Form(""),
    joki_id: int = Depends(get_current_joki_id),
    user: dict = Depends(get_current_joki),
):
    await _process_upload(
        request=request,
        penugasan_id=penugasan_id,
        file=file,
        catatan=catatan,
        csrf_token=csrf_token,
        joki_id=joki_id,
        user=user,
    )
    return RedirectResponse(
        url=f"/portal-joki/penugasan/{penugasan_id}?upload=success",
        status_code=303,
    )


@android_router.post(
    "/{penugasan_id}/upload",
    name="portal_joki_android_penugasan_upload",
)
async def android_upload_penugasan_result(
    request: Request,
    penugasan_id: int,
    file: UploadFile = File(...),
    catatan: str = Form(""),
    csrf_token: str = Form(""),
    joki_id: int = Depends(get_current_joki_id),
    user: dict = Depends(get_current_joki),
):
    result = await _process_upload(
        request=request,
        penugasan_id=penugasan_id,
        file=file,
        catatan=catatan,
        csrf_token=csrf_token,
        joki_id=joki_id,
        user=user,
    )
    file_url = (
        f"/api/portal-joki/penugasan/{penugasan_id}/upload/"
        f"{result.upload_id}/file"
    )
    return JSONResponse(
        status_code=201,
        content={
            "success": True,
            "message": result.message,
            "data": {
                "penugasan_id": penugasan_id,
                "upload_id": result.upload_id,
                "file_url": file_url,
            },
            "warnings": result.warnings,
        },
    )


@android_router.get(
    "/{penugasan_id}/upload/{upload_id}/file",
    name="portal_joki_android_penugasan_upload_file",
)
@router.get(
    "/{penugasan_id}/upload/{upload_id}/file",
    name="portal_joki_penugasan_upload_file",
)
async def view_upload_file(
    penugasan_id: int,
    upload_id: int,
    joki_id: int = Depends(get_current_joki_id),
):
    detail = AssignmentService.detail(penugasan_id=penugasan_id, joki_id=joki_id)
    if not detail.success:
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    try:
        file_data = UploadFeatureService.get_display_file(upload_id, penugasan_id)
    except UnsupportedUploadFormat as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    if not file_data:
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    record, stored_path = file_data
    media_type = str(record.get("mime_type") or "").lower()
    return FileResponse(
        path=stored_path,
        media_type=media_type,
        headers={"Content-Disposition": "inline", "X-Content-Type-Options": "nosniff"},
    )
