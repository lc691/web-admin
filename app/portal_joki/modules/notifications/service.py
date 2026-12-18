"""Layanan notifikasi event Portal Joki."""

from typing import Any, Dict, List

from app.portal_joki.repositories.notifications.notifications_repository import (
    NotificationRepository,
)

from app.utils.logger import log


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
        normalized = dict(payload)
        normalized["title"] = str(normalized.get("title") or "")[:160]
        normalized["message"] = str(normalized.get("message") or "")[:500]
        normalized["url"] = str(normalized.get("url") or "")[:500]
        normalized["event_key"] = str(normalized.get("event_key") or "")[:200]
        if (
            normalized.get("recipient_type") not in {"admin", "joki"}
            or normalized.get("event_type")
            not in {"task_assigned", "upload_submitted", "task_approved", "task_revision"}
            or not normalized["event_key"]
        ):
            log.error("Payload notifikasi Portal Joki tidak valid")
            return

        try:
            NotificationRepository.create_once(**normalized)
            return True
        except Exception:
            log.exception("Gagal menyimpan notifikasi Portal Joki")
            return False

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
    ) -> bool:
        """Notifikasi upload baru kepada seluruh Admin."""
        try:
            admin_ids = NotificationRepository.list_admin_ids()
        except Exception:
            log.exception(
                "Gagal mengambil penerima notifikasi admin Portal Joki"
            )
            return False

        recipients = [int(admin_id) for admin_id in (admin_ids or []) if admin_id]
        if not recipients:
            log.warning("Tidak ada Admin Portal Joki untuk menerima notifikasi upload")
            return False

        delivered = True
        for admin_id in recipients:
            delivered = cls._safe_create(
                recipient_type="admin",
                recipient_id=admin_id,
                event_type="upload_submitted",
                event_key=f"upload:{upload_id}:submitted",
                assignment_id=int(assignment_id),
                title="Upload penugasan baru",
                message=(
                    f"{joki_name} mengirim upload untuk "
                    f"penugasan #{assignment_id}."
                ),
                url=f"/admin/portal-joki/penugasan/{assignment_id}",
            ) and delivered
        return delivered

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
    def admin_recipient_id(admin: Dict[str, Any]) -> int:
        """Map a login identity to a notification ID without ID collisions."""
        raw_id = admin.get("user_id") or admin.get("id")
        try:
            admin_id = int(raw_id)
        except (TypeError, ValueError) as exc:
            raise ValueError("Identitas Admin tidak valid.") from exc
        if admin_id < 1:
            raise ValueError("Identitas Admin tidak valid.")
        if admin.get("auth_source") == "portal_joki_admin_users":
            return -admin_id
        return admin_id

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


    @staticmethod
    def mark_read(notification_id: int, recipient_type: str, recipient_id: int) -> bool:
        """Tandai hanya notifikasi milik penerima terautentikasi sebagai dibaca."""
        if recipient_type not in {"admin", "joki"}:
            return False
        try:
            notification_id = int(notification_id)
            recipient_id = int(recipient_id)
        except (TypeError, ValueError):
            return False
        if notification_id < 1 or recipient_id == 0:
            return False
        if recipient_type == "joki" and recipient_id < 1:
            return False
        return NotificationRepository.mark_read(
            notification_id,
            recipient_type,
            recipient_id,
        )

    @classmethod
    def notify_status_transition(cls, assignment_id: int, result) -> None:
        """Send one inbox event when an assignment enters revision or completion."""
        if not getattr(result, "success", False):
            return
        old_status = result.old_status
        new_status = result.status
        data = getattr(result, "data", None) or {}
        joki_id = data.get("joki_id")
        if old_status == new_status or not joki_id:
            return

        from uuid import uuid4

        transition_id = uuid4().hex
        if new_status == 2:
            cls.notify_status_revision(
                assignment_id=assignment_id,
                joki_id=int(joki_id),
                transition_id=transition_id,
            )
        elif new_status == 3:
            cls.notify_status_approval(
                assignment_id=assignment_id,
                joki_id=int(joki_id),
                transition_id=transition_id,
            )


# Stable feature-facing name for Web, Android, and event producers.
NotificationFeatureService = NotificationService
