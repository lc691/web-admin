"""Secure upload storage and file access shared by Web and Android routes."""
import os
import uuid
from pathlib import Path
from typing import Optional

from app.portal_joki.repositories.uploads.upload_repository import UploadRepository
from app.portal_joki.modules.notifications.service import NotificationFeatureService as NotificationService
from app.portal_joki.services.uploads.upload_service import UploadService
from app.utils.logger import log


UPLOAD_DIR = Path(
    os.getenv("PORTAL_JOKI_UPLOAD_DIR", "/var/lib/web-admin/portal_joki_uploads")
).expanduser().resolve()
LEGACY_UPLOAD_DIR = Path("/opt/web-admin/templates/assets/images/portal_joki").resolve()
MAX_FILE_SIZE = 10 * 1024 * 1024
ALLOWED_DISPLAY_MIME_TYPES = frozenset({
    "image/jpeg", "image/png", "image/gif", "image/webp", "image/bmp", "image/tiff",
})
IMAGE_SIGNATURES = (
    (b"\xff\xd8\xff", ".jpg", "image/jpeg"),
    (b"\x89PNG\r\n\x1a\n", ".png", "image/png"),
    (b"GIF87a", ".gif", "image/gif"),
    (b"GIF89a", ".gif", "image/gif"),
    (b"BM", ".bmp", "image/bmp"),
    (b"II*\x00", ".tiff", "image/tiff"),
    (b"MM\x00*", ".tiff", "image/tiff"),
)


class UploadValidationError(ValueError):
    def __init__(self, detail: str, status_code: int = 400):
        super().__init__(detail)
        self.status_code = status_code


class UnsupportedUploadFormat(UploadValidationError):
    def __init__(self):
        super().__init__("Format file tidak dapat ditampilkan.", status_code=415)


class UploadFeatureService:
    @staticmethod
    def detect_image(data: bytes) -> tuple[str, str] | None:
        for signature, extension, mime_type in IMAGE_SIGNATURES:
            if data.startswith(signature):
                return extension, mime_type
        if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            return ".webp", "image/webp"
        return None

    @staticmethod
    def _remove_partial_file(path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            log.exception("Gagal membersihkan file upload sementara: %s", path)

    @staticmethod
    def store_upload(
        *,
        penugasan_id: int,
        data: bytes,
        original_filename: Optional[str],
        catatan: str,
        joki_id: int,
        joki_name: str = "Joki",
    ):
        if not data:
            raise UploadValidationError("File kosong.")
        if len(data) > MAX_FILE_SIZE:
            raise UploadValidationError("Ukuran file maksimal 10 MB.", status_code=413)

        detected = UploadFeatureService.detect_image(data)
        if not detected:
            raise UploadValidationError(
                "File harus berupa gambar JPEG, PNG, GIF, WEBP, BMP, atau TIFF yang valid."
            )

        extension, mime_type = detected
        safe_name = Path(original_filename or "hasil").name[:180] or "hasil"
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        destination = (UPLOAD_DIR / f"{uuid.uuid4().hex}{extension}").resolve()
        if destination.parent != UPLOAD_DIR:
            raise UploadValidationError("Nama file tidak valid.")

        try:
            destination.write_bytes(data)
            result = UploadService.execute(
                penugasan_id=penugasan_id,
                file_path=str(destination),
                original_filename=safe_name,
                mime_type=mime_type,
                file_size=len(data),
                catatan=catatan,
                expected_joki_id=joki_id,
            )
        except Exception:
            UploadFeatureService._remove_partial_file(destination)
            raise

        if not result.success:
            UploadFeatureService._remove_partial_file(destination)
            raise UploadValidationError(result.message)

        # Notification delivery must never remove a file already committed to the DB.
        try:
            notification_sent = NotificationService.notify_upload(
                assignment_id=penugasan_id,
                upload_id=result.upload_id,
                joki_name=joki_name,
            )
            if notification_sent is False:
                log.warning("Upload tersimpan tetapi notifikasi admin gagal dikirim")
                result.warnings.append("Upload tersimpan, tetapi notifikasi admin gagal dikirim.")
        except Exception:
            log.exception("Upload tersimpan tetapi notifikasi admin gagal dikirim")
            result.warnings.append("Upload tersimpan, tetapi notifikasi admin gagal dikirim.")
        return result

    @staticmethod
    def list_by_assignment(penugasan_id: int):
        return UploadRepository.get_by_penugasan(penugasan_id)

    @staticmethod
    def get_display_file(upload_id: int, penugasan_id: int):
        record = UploadRepository.get(upload_id)
        if not record or int(record.get("penugasan_id") or 0) != int(penugasan_id):
            return None

        path = Path(str(record.get("file_path") or "")).expanduser().resolve()
        allowed = False
        for root in (UPLOAD_DIR, LEGACY_UPLOAD_DIR):
            try:
                path.relative_to(root)
                allowed = True
                break
            except ValueError:
                continue

        if not allowed or not path.is_file():
            return None

        media_type = str(record.get("mime_type") or "").lower()
        if media_type not in ALLOWED_DISPLAY_MIME_TYPES:
            raise UnsupportedUploadFormat()
        return record, path
