"""Layanan notifikasi event Portal Joki."""

import logging
from typing import Any, Dict, List

from app.portal_joki.repositories.notifications.notifications_repository import (
    NotificationRepository,
)

log = logging.getLogger(__name__)


class NotificationService:
    """
    Menangani pembuatan dan pengambilan notifikasi Portal Joki.

    Karakteristik:
    - Non-blocking.
    - Idempotent.
    - Terpusat untuk Admin dan Joki.
    """

    @staticmethod
    def _safe_create(**payload: Any) -> None:
        """Membuat notifikasi tanpa mengganggu proses bisnis utama."""
        try:
            NotificationRepository.create_once(**payload)
        except Exception:
            log.exception("Gagal menyimpan notifikasi Portal Joki")

    @classmethod
    def notify_assignment(cls, assignment_id: int, joki_id: int) -> None:
        """Notifikasi penugasan baru kepada Joki."""
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_assigned",
            event_key=f"assignment:{assignment_id}:assigned",
            assignment_id=int(assignment_id),
            title="Penugasan baru",
            message=f"Admin memberikan penugasan #{assignment_id} kepada Anda.",
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    @classmethod
    def notify_upload(
        cls,
        assignment_id: int,
        upload_id: int,
        joki_name: str = "Joki",
    ) -> None:
        """Notifikasi upload baru kepada seluruh Admin."""
        try:
            admin_ids = NotificationRepository.list_active_admin_ids()
        except Exception:
            log.exception(
                "Gagal mengambil penerima notifikasi admin Portal Joki"
            )
            return

        for admin_id in admin_ids or []:
            if not admin_id:
                continue

            cls._safe_create(
                recipient_type="admin",
                recipient_id=int(admin_id),
                event_type="upload_submitted",
                event_key=f"upload:{upload_id}:submitted",
                assignment_id=int(assignment_id),
                title="Upload penugasan baru",
                message=(
                    f"{joki_name} mengirim upload untuk "
                    f"penugasan #{assignment_id}."
                ),
                url=f"/admin/portal-joki/penugasan/{assignment_id}",
            )

    @classmethod
    def notify_approval(
        cls,
        assignment_id: int,
        review_id: int,
        joki_id: int,
    ) -> None:
        """Notifikasi persetujuan melalui proses Review."""
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_approved",
            event_key=f"review:{review_id}:approved",
            assignment_id=int(assignment_id),
            title="Tugas disetujui",
            message=(
                f"Admin menyetujui penyelesaian "
                f"penugasan #{assignment_id}."
            ),
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    @classmethod
    def notify_revision(
        cls,
        assignment_id: int,
        review_id: int,
        joki_id: int,
        komentar: str | None = None,
    ) -> None:
        """Notifikasi revisi melalui proses Review."""
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_revision",
            event_key=f"review:{review_id}:revision",
            assignment_id=int(assignment_id),
            title="Pekerjaan perlu direvisi",
            message=(
                f"Admin meminta revisi untuk penugasan #{assignment_id}. "
                f"Catatan: {komentar or 'Silakan periksa kembali hasil pekerjaan.'}"
            ),
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    # ============================================================
    # NOTIFIKASI PERUBAHAN STATUS MELALUI DROPDOWN ADMIN
    # ============================================================

    @classmethod
    def notify_status_revision(
        cls,
        assignment_id: int,
        joki_id: int,
        transition_id: str,
    ) -> None:
        """Notifikasi ketika Admin mengubah status menjadi Revisi."""
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_revision",
            event_key=(
                f"assignment:{assignment_id}:"
                f"transition:{transition_id}:revision"
            ),
            assignment_id=int(assignment_id),
            title="Pekerjaan perlu direvisi",
            message=(
                f"Admin meminta revisi untuk penugasan #{assignment_id}. "
                "Silakan periksa kembali hasil pekerjaan Anda."
            ),
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    @classmethod
    def notify_status_approval(
        cls,
        assignment_id: int,
        joki_id: int,
        transition_id: str,
    ) -> None:
        """Notifikasi ketika Admin mengubah status menjadi Selesai."""
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_approved",
            event_key=(
                f"assignment:{assignment_id}:"
                f"transition:{transition_id}:approved"
            ),
            assignment_id=int(assignment_id),
            title="Tugas disetujui",
            message=(
                f"Admin menyetujui penyelesaian "
                f"penugasan #{assignment_id}."
            ),
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    @staticmethod
    def inbox(
        recipient_type: str,
        recipient_id: int,
    ) -> Dict[str, Any]:
        """Mengambil maksimal 10 notifikasi terbaru dan jumlah belum dibaca."""
        notifications: List[Dict[str, Any]] = (
            NotificationRepository.list_recent(
                recipient_type,
                int(recipient_id),
                limit=10,
            )
        )

        return {
            "notifications": notifications,
            "unread_count": NotificationRepository.unread_count(
                recipient_type,
                int(recipient_id),
            ),
        }
