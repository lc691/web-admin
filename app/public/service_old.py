"""
Public Website Service
======================

Business logic untuk Public Website DCSTV.

Service bertugas:
- Mengambil data dari repository
- Menggabungkan beberapa sumber data
- Menyiapkan payload yang siap digunakan oleh routes/template
- Menangani fallback dan normalisasi sederhana

Service TIDAK melakukan SQL secara langsung.
"""

from typing import Any, Dict, List, Optional

from app.public.repository_old import PublicRepository
from app.utils.logger import log


class PublicService:
    """Service layer untuk Public Website DCSTV."""

    # ==========================================================
    # HOMEPAGE
    # ==========================================================

    @staticmethod
    def get_homepage_data(
        trending_limit: int = 10,
        latest_limit: int = 10,
        popular_limit: int = 10,
    ) -> Dict[str, Any]:
        """
        Mengambil seluruh data yang diperlukan homepage.

        Sumber:
        - Trending      → trending_cache
        - Terbaru       → shows
        - Populer       → show_ctr + shows
        - VIP Packages  → vip_packages
        """

        try:
            trending = PublicRepository.get_trending(
                limit=trending_limit
            )

            latest_shows = PublicRepository.get_latest_shows(
                limit=latest_limit
            )

            popular_shows = PublicRepository.get_popular_shows(
                limit=popular_limit
            )

            vip_packages = PublicRepository.get_vip_packages()

            return {
                "trending": trending,
                "latest_shows": latest_shows,
                "popular_shows": popular_shows,
                "vip_packages": vip_packages,

                # Statistik sederhana untuk kebutuhan UI.
                "stats": {
                    "trending_count": len(trending),
                    "latest_count": len(latest_shows),
                    "popular_count": len(popular_shows),
                    "vip_package_count": len(vip_packages),
                },
            }

        except Exception as e:
            log.error(
                f"[PublicService] get_homepage_data error: {e}",
                exc_info=True,
            )

            # Homepage tetap bisa dirender walaupun salah satu
            # query mengalami masalah.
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

    # ==========================================================
    # SHOW DETAIL
    # ==========================================================

    @staticmethod
    def get_show_detail(show_id: int) -> Optional[Dict[str, Any]]:
        """
        Mengambil detail drama beserta episode.

        Return:
        {
            "show": {...},
            "episodes": [...],
            "episode_count": int,
            "free_episode_count": int,
            "vip_episode_count": int,
        }
        """

        try:
            show = PublicRepository.get_show_by_id(show_id)

            if not show:
                return None

            episodes = PublicRepository.get_show_episodes(show_id)

            free_episode_count = sum(
                1
                for episode in episodes
                if not episode.get("is_paid", False)
            )

            vip_episode_count = sum(
                1
                for episode in episodes
                if episode.get("is_paid", False)
            )

            return {
                "show": show,
                "episodes": episodes,
                "episode_count": len(episodes),
                "free_episode_count": free_episode_count,
                "vip_episode_count": vip_episode_count,
            }

        except Exception as e:
            log.error(
                f"[PublicService] get_show_detail "
                f"show_id={show_id}: {e}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # SHOW CARD NORMALIZER
    # ==========================================================

    @staticmethod
    def normalize_show_card(show: Dict[str, Any]) -> Dict[str, Any]:
        """
        Menormalisasi data drama agar template tidak perlu
        melakukan terlalu banyak pengecekan.

        Bisa digunakan untuk:
        - trending
        - latest
        - popular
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
    # NORMALIZE HOMEPAGE
    # ==========================================================

    @classmethod
    def prepare_homepage_data(
        cls,
        trending_limit: int = 10,
        latest_limit: int = 10,
        popular_limit: int = 10,
    ) -> Dict[str, Any]:
        """
        Mengambil dan menormalisasi data homepage.

        Method ini yang nantinya paling cocok dipanggil
        langsung oleh routes.py.
        """

        data = cls.get_homepage_data(
            trending_limit=trending_limit,
            latest_limit=latest_limit,
            popular_limit=popular_limit,
        )

        data["trending"] = [
            cls.normalize_show_card(item)
            for item in data.get("trending", [])
        ]

        data["latest_shows"] = [
            cls.normalize_show_card(item)
            for item in data.get("latest_shows", [])
        ]

        data["popular_shows"] = [
            cls.normalize_show_card(item)
            for item in data.get("popular_shows", [])
        ]

        return data

    # ==========================================================
    # VIP PACKAGES
    # ==========================================================

    @staticmethod
    def get_vip_packages() -> List[Dict[str, Any]]:
        """
        Mengambil paket VIP aktif.

        Dipisahkan sebagai method tersendiri supaya nanti
        bisa digunakan oleh halaman /vip tanpa mengambil
        seluruh homepage.
        """

        try:
            return PublicRepository.get_vip_packages()

        except Exception as e:
            log.error(
                f"[PublicService] get_vip_packages error: {e}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # SINGLE SHOW
    # ==========================================================

    @staticmethod
    def get_show(show_id: int) -> Optional[Dict[str, Any]]:
        """
        Mengambil satu drama tanpa episode.

        Berguna untuk kebutuhan sederhana seperti:
        - metadata
        - API
        - validasi keberadaan drama
        """

        try:
            return PublicRepository.get_show_by_id(show_id)

        except Exception as e:
            log.error(
                f"[PublicService] get_show "
                f"show_id={show_id}: {e}",
                exc_info=True,
            )
            return None
