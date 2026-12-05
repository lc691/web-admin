"""Authenticated admin preview endpoint for Portal Joki uploads."""
from pathlib import Path
import os

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from app.dependencies.auth import require_admin
from app.portal_joki.repositories.uploads.upload_repository import UploadRepository

router = APIRouter()

UPLOAD_DIR = Path(
    os.getenv("PORTAL_JOKI_UPLOAD_DIR", "/var/lib/web-admin/portal_joki_uploads")
).expanduser().resolve()
LEGACY_UPLOAD_DIR = Path(
    "/opt/web-admin/templates/assets/images/portal_joki"
).resolve()

ALLOWED_MIME_TYPES = {
    "image/jpeg", "image/png", "image/gif", "image/webp",
    "image/bmp", "image/tiff",
}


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

    record = UploadRepository.get(upload_id)
    if not record or int(record.get("penugasan_id") or 0) != int(penugasan_id):
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    stored_path = Path(str(record.get("file_path") or "")).expanduser().resolve()
    allowed = False
    for root in (UPLOAD_DIR, LEGACY_UPLOAD_DIR):
        try:
            stored_path.relative_to(root)
            allowed = True
            break
        except ValueError:
            continue

    if not allowed or not stored_path.is_file():
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    media_type = str(record.get("mime_type") or "").lower()
    if media_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=415, detail="Format file tidak dapat ditampilkan.")

    return FileResponse(
        path=stored_path,
        media_type=media_type,
        headers={
            "Content-Disposition": "inline",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
        },
    )
