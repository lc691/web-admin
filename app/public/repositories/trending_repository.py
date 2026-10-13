"""
Trending Repository
====================

Repository untuk data trending.
"""

from typing import Any, Dict, List

from app.public.repositories.base_repository import BaseRepository
from app.utils.logger import log


class TrendingRepository(BaseRepository):
    """Repository untuk tabel trending_cache."""

    TRENDING_COLUMNS = [
        "show_id", "title", "thumbnail_url", "score",
        "total_plays", "last_played", "rank"
    ]

    def get_trending(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Mengambil drama trending dari trending_cache.
        """
        limit = max(1, min(limit, 50))

        try:
            rows = self._execute_query(
                """
                SELECT
                    tc.show_id,
                    tc.title,
                    tc.thumbnail_url,
                    tc.score,
                    tc.total_plays,
                    tc.last_played,
                    tc.rank
                FROM trending_cache tc
                WHERE tc.title IS NOT NULL
                ORDER BY
                    tc.rank ASC NULLS LAST,
                    tc.score DESC
                LIMIT %s
                """,
                (limit,)
            )

            return self._format_rows(rows, self.TRENDING_COLUMNS)

        except Exception as e:
            self._log.error(f"[TrendingRepository] get_trending error: {e}", exc_info=True)
            return []
