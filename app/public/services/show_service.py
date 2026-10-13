"""
Show Service
============

Service layer untuk operasi public show/drama.
"""

from typing import Any, Dict, List, Optional

from app.public.repositories.show_repository import ShowRepository
from app.public.services.base_service import BaseService


class ShowService(BaseService):
    """Service untuk operasi show/drama public."""

    def __init__(self) -> None:
        super().__init__()

        self.show_repository = ShowRepository()

    # ==========================================================
    # SHOW DETAIL
    # ==========================================================

    def get_show_detail(
        self,
        show_id: int,
    ) -> Optional[Dict[str, Any]]:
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
            show = self.show_repository.get_show_by_id(show_id)

            if not show:
                return None

            episodes = self.show_repository.get_show_episodes(show_id)

            # --------------------------------------------------
            # Normalisasi show
            # --------------------------------------------------

            show = self.normalize_show_card(show)

            # --------------------------------------------------
            # Normalisasi episode
            # --------------------------------------------------

            episodes = [
                self.normalize_episode(episode)
                for episode in episodes
            ]

            # --------------------------------------------------
            # Episode statistics
            # --------------------------------------------------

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

        except Exception as exc:
            self._log.error(
                f"[ShowService] get_show_detail error: {exc}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # SINGLE SHOW
    # ==========================================================

    def get_show(
        self,
        show_id: int,
    ) -> Optional[Dict[str, Any]]:
        """
        Mengambil satu drama tanpa episode.

        Hasil sudah dinormalisasi untuk kebutuhan public UI.
        """

        try:
            show = self.show_repository.get_show_by_id(show_id)

            if not show:
                return None

            return self.normalize_show_card(show)

        except Exception as exc:
            self._log.error(
                f"[ShowService] get_show error: {exc}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # SEARCH
    # ==========================================================

    def search_shows(
        self,
        query: str,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """
        Mencari drama berdasarkan query.
        """

        try:
            results = self.show_repository.search_shows(
                query,
                limit,
            )

            return [
                self.normalize_show_card(show)
                for show in results
            ]

        except Exception as exc:
            self._log.error(
                f"[ShowService] search_shows error: {exc}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # POPULAR
    # ==========================================================

    def get_popular_shows(
        self,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Mengambil drama populer.
        """

        try:
            shows = self.show_repository.get_popular_shows(limit)

            return [
                self.normalize_show_card(show)
                for show in shows
            ]

        except Exception as exc:
            self._log.error(
                f"[ShowService] get_popular_shows error: {exc}",
                exc_info=True,
            )
            return []
