"""Authenticated admin preview endpoint for Portal Joki uploads."""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from app.dependencies.auth import require_admin
from app.portal_joki.modules.uploads.service import (
    UploadFeatureService,
    UnsupportedUploadFormat,
)

router = APIRouter()


@router.get(
    "/{penugasan_id}/upload/{upload_id}/preview",
    name="portal_joki_admin_upload_preview",
)
async def preview_penugasan_upload(
    request: Request,
    penugasan_id: int,
    upload_id: int,
):
    """Preview upload after admin authentication and assignment ownership checks."""
    require_admin(request)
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
        headers={
            "Content-Disposition": "inline",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )
