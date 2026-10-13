"""
VIP Repository
==============

Repository untuk mengambil data VIP dari database public.

Sumber data:
- vip_packages : daftar paket VIP
- users        : status VIP user
- vip_users    : riwayat VIP user
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from app.public.repositories.base_repository import BaseRepository


class VIPRepository(BaseRepository):
    """Repository untuk data VIP."""

    # ==========================================================
    # COLUMNS
    # ==========================================================

    PACKAGE_COLUMNS = [
        "paket_name",
        "alias",
        "basic_days",
        "total_days",
        "is_promo_once",
        "display_label",
        "price",
        "created_at",
        "updated_at",
    ]

    USER_VIP_COLUMNS = [
        "is_vip",
        "vip_expired",
        "vip_start",
        "free_access_count",
        "last_free_access",
        "is_vip_active",
    ]

    VIP_HISTORY_COLUMNS = [
        "username",
        "start_date",
        "end_date",
        "paket",
        "status",
        "source_bot",
        "reminder_status",
    ]

    # ==========================================================
    # VIP PACKAGES
    # ==========================================================

    def get_vip_packages(self) -> List[Dict[str, Any]]:
        """Mengambil semua paket VIP yang aktif."""

        query = """
            SELECT
                paket_name,
                alias,
                basic_days,
                total_days,
                is_promo_once,
                display_label,
                price,
                created_at,
                updated_at
            FROM vip_packages
            WHERE is_active = TRUE
            ORDER BY
                total_days ASC,
                price ASC
        """

        try:
            rows = self._execute_query(query)
            return self._format_rows(rows, self.PACKAGE_COLUMNS)

        except Exception as exc:
            self._log.error(
                f"[VIPRepository] get_vip_packages error: {exc}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # USER VIP STATUS
    # ==========================================================

    def get_user_vip_status(
        self,
        user_id: int,
    ) -> Optional[Dict[str, Any]]:
        """Mengambil status VIP user."""

        query = """
            SELECT
                is_vip,
                vip_expired,
                vip_start,
                free_access_count,
                last_free_access
            FROM users
            WHERE user_id = %s
              AND is_active = TRUE
            LIMIT 1
        """

        try:
            row = self._execute_query(
                query,
                (user_id,),
                fetch_one=True,
            )

            if not row:
                return None

            result = dict(
                zip(
                    self.USER_VIP_COLUMNS[:5],
                    row,
                )
            )

            vip_expired = result.get("vip_expired")

            result["is_vip_active"] = bool(
                result.get("is_vip")
                and vip_expired
                and vip_expired > datetime.now()
            )

            return result

        except Exception as exc:
            self._log.error(
                f"[VIPRepository] get_user_vip_status error: {exc}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # VIP HISTORY
    # ==========================================================

    def get_vip_history(
        self,
        user_id: int,
    ) -> List[Dict[str, Any]]:
        """Mengambil riwayat VIP user."""

        query = """
            SELECT
                username,
                start_date,
                end_date,
                paket,
                status,
                source_bot,
                reminder_status
            FROM vip_users
            WHERE user_id = %s
            ORDER BY start_date DESC
        """

        try:
            rows = self._execute_query(
                query,
                (user_id,),
            )

            return self._format_rows(
                rows,
                self.VIP_HISTORY_COLUMNS,
            )

        except Exception as exc:
            self._log.error(
                f"[VIPRepository] get_vip_history error: {exc}",
                exc_info=True,
            )
            return []
