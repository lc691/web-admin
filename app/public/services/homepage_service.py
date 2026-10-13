"""
Homepage Service
================

Service untuk menyiapkan seluruh data yang
dibutuhkan oleh public homepage Dracin.
"""

from typing import Any

from app.public.repositories.show_repository import ShowRepository
from app.public.repositories.trending_repository import TrendingRepository
from app.public.repositories.vip_repository import VIPRepository
from app.public.services.base_service import BaseService


class HomepageService(BaseService):
    """Service utama untuk public homepage."""

    def __init__(self) -> None:
        super().__init__()

        self.show_repository = ShowRepository()
        self.trending_repository = TrendingRepository()
        self.vip_repository = VIPRepository()

    # ==========================================================
    # HOMEPAGE
    # ==========================================================

    def get_homepage_data(
        self,
        trending_limit: int = 10,
        latest_limit: int = 10,
        popular_limit: int = 10,
    ) -> dict[str, Any]:
        """
        Mengambil dan menyiapkan seluruh data homepage.

        Data yang disediakan:
        - Trending drama
        - Drama terbaru
        - Drama populer
        - Paket VIP
        - Statistik sederhana
        """

        try:
            # --------------------------------------------------
            # Ambil data dari repository
            # --------------------------------------------------

            trending = self.trending_repository.get_trending(
                limit=trending_limit,
            )

            latest_shows = self.show_repository.get_latest_shows(
                limit=latest_limit,
            )

            popular_shows = self.show_repository.get_popular_shows(
                limit=popular_limit,
            )

            vip_packages = self.vip_repository.get_vip_packages()

            # --------------------------------------------------
            # Normalisasi data
            # --------------------------------------------------

            trending = [
                self.normalize_show_card(show)
                for show in trending
            ]

            latest_shows = [
                self.normalize_show_card(show)
                for show in latest_shows
            ]

            popular_shows = [
                self.normalize_show_card(show)
                for show in popular_shows
            ]

            vip_packages = [
                self.normalize_vip_package(package)
                for package in vip_packages
            ]

            # --------------------------------------------------
            # Response
            # --------------------------------------------------

            return {
                "trending": trending,
                "latest_shows": latest_shows,
                "popular_shows": popular_shows,
                "vip_packages": vip_packages,
                "stats": {
                    "trending_count": len(trending),
                    "latest_count": len(latest_shows),
                    "popular_count": len(popular_shows),
                    "vip_package_count": len(vip_packages),
                },
            }

        except Exception as exc:
            self._log.error(
                "[HomepageService] "
                f"get_homepage_data error: {exc}",
                exc_info=True,
            )

            return self._empty_homepage_data()

    # ==========================================================
    # FALLBACK
    # ==========================================================

    @staticmethod
    def _empty_homepage_data() -> dict[str, Any]:
        """
        Response kosong ketika terjadi error database
        atau error pada proses pengambilan data.
        """

        return {
            "trending": [],
            "latest_shows": [],
            "popular_shows": [],
            "vip_packages": [],
            "stats": {
                "trending_count": 0,
                "latest_count": 0,
                "popular_count": 0,
                "vip_package_count": 0,
            },
        }
