"""Create non-blocking, idempotent Portal Joki event notifications."""

import logging
from typing import Any, Dict, List

from app.portal_joki.repositories.notifications.notifications_repository import NotificationRepository

log = logging.getLogger(__name__)


class NotificationService:
    """Notification event handlers; notification outages never undo business actions."""

    @staticmethod
    def _safe_create(**payload: Any) -> None:
        try:
            NotificationRepository.create_once(**payload)
        except Exception:
            log.exception("Gagal menyimpan notifikasi Portal Joki")

    @classmethod
    def notify_assignment(cls, assignment_id: int, joki_id: int) -> None:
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
    def notify_upload(cls, assignment_id: int, upload_id: int, joki_name: str = "Joki") -> None:
        try:
            admin_ids = NotificationRepository.list_active_admin_ids()
        except Exception:
            log.exception("Gagal mengambil penerima notifikasi admin Portal Joki")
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
                message=f"{joki_name} mengirim upload untuk penugasan #{assignment_id}.",
                url=f"/admin/portal-joki/penugasan/{assignment_id}",
            )

    @classmethod
    def notify_approval(cls, assignment_id: int, review_id: int, joki_id: int) -> None:
        cls._safe_create(
            recipient_type="joki",
            recipient_id=int(joki_id),
            event_type="task_approved",
            event_key=f"review:{review_id}:approved",
            assignment_id=int(assignment_id),
            title="Tugas disetujui",
            message=f"Admin menyetujui penyelesaian penugasan #{assignment_id}.",
            url=f"/portal-joki/penugasan/{assignment_id}",
        )

    @staticmethod
    def inbox(recipient_type: str, recipient_id: int) -> Dict[str, Any]:
        notifications: List[Dict[str, Any]] = NotificationRepository.list_recent(
            recipient_type, int(recipient_id), limit=10
        )
        return {
            "notifications": notifications,
            "unread_count": NotificationRepository.unread_count(
                recipient_type, int(recipient_id)
            ),
        }
