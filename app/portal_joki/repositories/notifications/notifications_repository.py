"""Persisted, recipient-scoped notifications for Portal Joki."""

from typing import Any, Dict, List, Optional

from app.core.database import get_dict_cursor_no_commit, get_dict_cursor_with_commit


class NotificationRepository:
    """Database operations for the Portal Joki notification inbox."""

    @staticmethod
    def list_admin_ids() -> List[int]:
        """
        Mengambil seluruh ID Admin yang terdaftar.

        Semua Admin menjadi penerima notifikasi Portal Joki,
        baik sedang login maupun sedang offline.

        Session login tidak digunakan untuk menentukan penerima.
        """
        with get_dict_cursor_no_commit() as (cursor, _):
            cursor.execute(
                """
                SELECT recipient_id
                FROM (
                    SELECT user_id::BIGINT AS recipient_id
                    FROM admins
                    WHERE user_id IS NOT NULL
                    UNION
                    SELECT -id AS recipient_id
                    FROM portal_joki_admin_users
                    WHERE is_active = TRUE
                ) AS admin_recipients
                ORDER BY recipient_id
                """
            )

            return [
                int(row["recipient_id"])
                for row in cursor.fetchall()
                if row.get("recipient_id") is not None
            ]

    @staticmethod
    def list_active_admin_ids() -> List[int]:
        """
        Compatibility alias untuk pemanggil lama.

        Gunakan list_admin_ids() untuk implementasi baru.
        """
        return NotificationRepository.list_admin_ids()

    @staticmethod
    def create_once(
        *,
        recipient_type: str,
        recipient_id: int,
        event_type: str,
        event_key: str,
        assignment_id: int,
        title: str,
        message: str,
        url: str,
    ) -> Optional[Dict[str, Any]]:
        with get_dict_cursor_with_commit() as (cursor, _):
            cursor.execute(
                """
                INSERT INTO portal_joki_notifications (
                    recipient_type, recipient_id, event_type, event_key,
                    assignment_id, title, message, url
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (recipient_type, recipient_id, event_key) DO NOTHING
                RETURNING id
                """,
                (
                    recipient_type,
                    recipient_id,
                    event_type,
                    event_key,
                    assignment_id,
                    title,
                    message,
                    url,
                ),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def list_recent(recipient_type: str, recipient_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 50))
        with get_dict_cursor_no_commit() as (cursor, _):
            cursor.execute(
                """
                SELECT id, event_type, assignment_id, title, message, url,
                       is_read, created_at
                FROM portal_joki_notifications
                WHERE recipient_type = %s AND recipient_id = %s
                ORDER BY created_at DESC, id DESC
                LIMIT %s
                """,
                (recipient_type, recipient_id, safe_limit),
            )
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def unread_count(recipient_type: str, recipient_id: int) -> int:
        with get_dict_cursor_no_commit() as (cursor, _):
            cursor.execute(
                """
                SELECT COUNT(*) AS count
                FROM portal_joki_notifications
                WHERE recipient_type = %s AND recipient_id = %s AND is_read = false
                """,
                (recipient_type, recipient_id),
            )
            row = cursor.fetchone() or {}
            return int(row.get("count", 0))

    @staticmethod
    def mark_read(notification_id: int, recipient_type: str, recipient_id: int) -> bool:
        with get_dict_cursor_with_commit() as (cursor, _):
            cursor.execute(
                """
                UPDATE portal_joki_notifications
                SET is_read = true, read_at = COALESCE(read_at, NOW())
                WHERE id = %s AND recipient_type = %s AND recipient_id = %s
                """,
                (notification_id, recipient_type, recipient_id),
            )
            return cursor.rowcount > 0
