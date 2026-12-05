"""Secure upload endpoint for Joki assignment results."""
from __future__ import annotations

import hmac
import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, RedirectResponse

from app.dependencies.auth import get_current_joki, get_current_joki_id
from app.portal_joki.repositories.uploads.upload_repository import UploadRepository
from app.portal_joki.services.assignments.detail_service import DetailService
from app.portal_joki.services.uploads.upload_service import UploadService
from app.portal_joki.services.notifications.notifications_service import NotificationService

router = APIRouter()
# New uploads must live outside the public templates/static tree.
# Configure PORTAL_JOKI_UPLOAD_DIR and grant the application user write access.
UPLOAD_DIR = Path(
    os.getenv("PORTAL_JOKI_UPLOAD_DIR", "/var/lib/web-admin/portal_joki_uploads")
).expanduser().resolve()
# Existing records may still point to the former public directory. It is accepted
# read-only during migration; new uploads are never written there.
LEGACY_UPLOAD_DIR = Path(
    "/opt/web-admin/templates/assets/images/portal_joki"
).resolve()
MAX_FILE_SIZE = 10 * 1024 * 1024

# Detect actual file signatures; do not trust browser-supplied MIME type.
SIGNATURES = (
    (b"\xff\xd8\xff", ".jpg", "image/jpeg"),
    (b"\x89PNG\r\n\x1a\n", ".png", "image/png"),
    (b"GIF87a", ".gif", "image/gif"),
    (b"GIF89a", ".gif", "image/gif"),
    (b"BM", ".bmp", "image/bmp"),
    (b"II*\x00", ".tiff", "image/tiff"),
    (b"MM\x00*", ".tiff", "image/tiff"),
)


def _detect_image(data: bytes) -> tuple[str, str] | None:
    for signature, extension, mime_type in SIGNATURES:
        if data.startswith(signature):
            return extension, mime_type
    # WebP: RIFF....WEBP
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp", "image/webp"
    return None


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


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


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
    # The token is issued with the authenticated session and rendered in the form.
    expected_token = str(user.get("_csrf_token") or "")
    if not expected_token or not csrf_token or not hmac.compare_digest(expected_token, csrf_token):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Token CSRF tidak valid. Muat ulang halaman.")

    # Verify ownership before accepting/writing any uploaded bytes.
    detail = DetailService.execute(penugasan_id=penugasan_id, joki_id=joki_id)
    if not detail.success:
        raise HTTPException(status_code=404, detail="Penugasan tidak ditemukan.")

    data = await _read_limited(file)
    detected = _detect_image(data)
    if not detected:
        raise HTTPException(status_code=400, detail="File harus berupa gambar JPEG, PNG, GIF, WEBP, BMP, atau TIFF yang valid.")

    extension, mime_type = detected
    safe_original_name = Path(file.filename or "hasil").name[:180]
    stored_name = f"{uuid.uuid4().hex}{extension}"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    destination = (UPLOAD_DIR / stored_name).resolve()
    if destination.parent != UPLOAD_DIR:
        raise HTTPException(status_code=400, detail="Nama file tidak valid.")

    try:
        destination.write_bytes(data)
        result = UploadService.execute(
            penugasan_id=penugasan_id,
            file_path=str(destination),
            original_filename=safe_original_name,
            mime_type=mime_type,
            file_size=len(data),
            catatan=catatan,
        )
        if not result.success:
            destination.unlink(missing_ok=True)
            raise HTTPException(status_code=400, detail=result.message)
        NotificationService.notify_upload(
            assignment_id=penugasan_id,
            upload_id=result.upload_id,
            joki_name=str(user.get("nama") or "Joki"),
        )
    except HTTPException:
        raise
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    return RedirectResponse(url=f"/portal-joki/penugasan/{penugasan_id}?upload=success", status_code=303)


@router.get("/{penugasan_id}/upload/{upload_id}/file", name="portal_joki_penugasan_upload_file")
async def view_upload_file(
    penugasan_id: int,
    upload_id: int,
    joki_id: int = Depends(get_current_joki_id),
):
    # Verify assignment ownership and that the upload belongs to that assignment.
    detail = DetailService.execute(penugasan_id=penugasan_id, joki_id=joki_id)
    if not detail.success:
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    record = UploadRepository.get(upload_id)
    if not record or int(record.get("penugasan_id") or 0) != int(penugasan_id):
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    stored_path = Path(str(record.get("file_path") or "")).resolve()
    allowed_roots = (UPLOAD_DIR, LEGACY_UPLOAD_DIR)
    if not any(_is_within(stored_path, root) for root in allowed_roots):
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")
    if not stored_path.is_file():
        raise HTTPException(status_code=404, detail="File tidak ditemukan.")

    allowed_mimes = {"image/jpeg", "image/png", "image/gif", "image/webp", "image/bmp", "image/tiff"}
    media_type = record.get("mime_type")
    if media_type not in allowed_mimes:
        raise HTTPException(status_code=415, detail="Format file tidak dapat ditampilkan.")

    return FileResponse(
        path=stored_path,
        media_type=media_type,
        headers={"Content-Disposition": "inline", "X-Content-Type-Options": "nosniff"},
    )
