"""
Base Service
============

Service dasar dengan helper dan normalisasi data
yang digunakan oleh public website Dracin.
"""

from typing import Any, Dict

from app.utils.logger import log


class BaseService:
    """Base service untuk public website."""

    def __init__(self) -> None:
        self._log = log

    # ==========================================================
    # SHOW
    # ==========================================================

    @staticmethod
    def normalize_show_card(show: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalisasi data drama untuk kebutuhan card.

        Menyiapkan:
        - thumbnail_display
        - status_label
        - status_class
        """

        thumbnail_url = (
            show.get("thumbnail_url")
            or show.get("thumbnail")
        )

        is_completed = bool(
            show.get("is_completed", False)
        )

        return {
            **show,
            "thumbnail_display": thumbnail_url,
            "status_label": (
                "Completed"
                if is_completed
                else "Ongoing"
            ),
            "status_class": (
                "success"
                if is_completed
                else "primary"
            ),
        }

    # ==========================================================
    # EPISODE
    # ==========================================================

    @staticmethod
    def normalize_episode(
        episode: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Normalisasi data episode.

        Menyiapkan:
        - is_paid_display
        - size_mb
        """

        is_paid = bool(
            episode.get("is_paid", False)
        )

        file_size = episode.get(
            "file_size",
            0,
        ) or 0

        return {
            **episode,
            "is_paid_display": (
                "VIP"
                if is_paid
                else "Free"
            ),
            "size_mb": round(
                file_size / (1024 * 1024),
                1,
            ),
        }

    # ==========================================================
    # VIP PACKAGE
    # ==========================================================

    @staticmethod
    def normalize_vip_package(
        package: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Normalisasi paket VIP.

        Menyiapkan:
        - price_formatted
        - days_label
        - price_per_day
        """

        price = package.get(
            "price",
            0,
        ) or 0

        days = package.get(
            "total_days",
            0,
        ) or 0

        return {
            **package,
            "price_formatted": (
                f"Rp {price:,.0f}"
                .replace(",", ".")
            ),
            "days_label": (
                f"{days} Hari"
            ),
            "price_per_day": (
                round(price / days, 2)
                if days > 0
                else 0
            ),
        }
