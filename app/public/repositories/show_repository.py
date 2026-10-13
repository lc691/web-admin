"""
Show Repository
===============

Repository untuk membaca data drama dari database public.

Tables:
    - shows
    - show_files
    - files
    - show_ctr
"""

from typing import Any, Dict, List, Optional

from app.public.repositories.base_repository import BaseRepository


class ShowRepository(BaseRepository):
    """Repository untuk data drama dan episode."""

    # ==========================================================
    # LATEST SHOWS
    # ==========================================================

    def get_latest_shows(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Mengambil drama terbaru."""

        limit = max(1, min(limit, 50))

        rows = self._execute_query(
            """
            SELECT
                s.id,
                s.title,
                s.sinopsis,
                s.thumbnail,
                s.thumbnail_url,
                s.hashtags,
                s.genre,
                s.is_adult,
                s.series_no,
                s.is_active,
                s.is_completed,
                s.source_id,
                s.updated_at,
                s.posted_at,
                s.created_at
            FROM shows s
            WHERE s.is_active = TRUE
            ORDER BY
                s.posted_at DESC NULLS LAST,
                s.id DESC
            LIMIT %s
            """,
            (limit,),
        )

        return self._format_rows(
            rows,
            [
                "id",
                "title",
                "sinopsis",
                "thumbnail",
                "thumbnail_url",
                "hashtags",
                "genre",
                "is_adult",
                "series_no",
                "is_active",
                "is_completed",
                "source_id",
                "updated_at",
                "posted_at",
                "created_at",
            ],
        )

    # ==========================================================
    # POPULAR SHOWS
    # ==========================================================

    def get_popular_shows(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Mengambil drama populer berdasarkan statistik CTR."""

        limit = max(1, min(limit, 50))

        rows = self._execute_query(
            """
            SELECT
                s.id,
                s.title,
                s.sinopsis,
                s.thumbnail,
                s.thumbnail_url,
                s.genre,
                s.is_adult,
                s.series_no,
                s.is_completed,
                COALESCE(c.impressions, 0) AS impressions,
                COALESCE(c.clicks, 0) AS clicks,
                COALESCE(c.ctr, 0) AS ctr,
                c.updated_at
            FROM shows s
            LEFT JOIN show_ctr c
                ON c.show_id = s.id
            WHERE s.is_active = TRUE
            ORDER BY
                COALESCE(c.clicks, 0) DESC,
                COALESCE(c.impressions, 0) DESC,
                COALESCE(c.ctr, 0) DESC,
                s.id DESC
            LIMIT %s
            """,
            (limit,),
        )

        return self._format_rows(
            rows,
            [
                "id",
                "title",
                "sinopsis",
                "thumbnail",
                "thumbnail_url",
                "genre",
                "is_adult",
                "series_no",
                "is_completed",
                "impressions",
                "clicks",
                "ctr",
                "updated_at",
            ],
        )

    # ==========================================================
    # SHOW BY ID
    # ==========================================================

    def get_show_by_id(
        self,
        show_id: int,
    ) -> Optional[Dict[str, Any]]:
        """Mengambil satu drama berdasarkan ID."""

        row = self._execute_query(
            """
            SELECT
                s.id,
                s.title,
                s.sinopsis,
                s.thumbnail,
                s.thumbnail_url,
                s.hashtags,
                s.genre,
                s.is_adult,
                s.series_no,
                s.is_active,
                s.is_completed,
                s.source_id,
                s.updated_at,
                s.posted_at,
                s.created_at
            FROM shows s
            WHERE s.id = %s
              AND s.is_active = TRUE
            LIMIT 1
            """,
            (show_id,),
            fetch_one=True,
        )

        return self._format_row(
            row,
            [
                "id",
                "title",
                "sinopsis",
                "thumbnail",
                "thumbnail_url",
                "hashtags",
                "genre",
                "is_adult",
                "series_no",
                "is_active",
                "is_completed",
                "source_id",
                "updated_at",
                "posted_at",
                "created_at",
            ],
        )

    # ==========================================================
    # EPISODES
    # ==========================================================

    def get_show_episodes(
        self,
        show_id: int,
    ) -> List[Dict[str, Any]]:
        """Mengambil seluruh episode sebuah drama."""

        rows = self._execute_query(
            """
            SELECT
                sf.id,
                sf.show_id,
                sf.file_id,
                sf.message_id AS show_file_message_id,
                sf.alias_name,

                f.file_name,
                f.file_type,
                f.file_size,
                f.message_id AS file_message_id,
                f.is_paid,
                f.date_added

            FROM show_files sf

            INNER JOIN files f
                ON f.id = sf.file_id

            WHERE sf.show_id = %s

            ORDER BY
                sf.id ASC
            """,
            (show_id,),
        )

        return self._format_rows(
            rows,
            [
                "id",
                "show_id",
                "file_id",
                "show_file_message_id",
                "alias_name",
                "file_name",
                "file_type",
                "file_size",
                "file_message_id",
                "is_paid",
                "date_added",
            ],
        )

    # ==========================================================
    # SEARCH
    # ==========================================================

    def search_shows(
        self,
        query: str,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """Mencari drama berdasarkan judul."""

        query = (query or "").strip()

        if not query:
            return []

        limit = max(1, min(limit, 100))

        rows = self._execute_query(
            """
            SELECT
                s.id,
                s.title,
                s.sinopsis,
                s.thumbnail_url,
                s.genre,
                s.is_adult,
                s.series_no,
                s.is_completed,

                ts_rank(
                    to_tsvector('simple', s.title),
                    plainto_tsquery('simple', %s)
                ) AS relevance

            FROM shows s

            WHERE s.is_active = TRUE
              AND to_tsvector('simple', s.title)
                  @@ plainto_tsquery('simple', %s)

            ORDER BY
                relevance DESC,
                s.id DESC

            LIMIT %s
            """,
            (query, query, limit),
        )

        return self._format_rows(
            rows,
            [
                "id",
                "title",
                "sinopsis",
                "thumbnail_url",
                "genre",
                "is_adult",
                "series_no",
                "is_completed",
                "relevance",
            ],
        )

    # ==========================================================
    # BULK GET
    # ==========================================================

    def get_shows_by_ids(
        self,
        show_ids: List[int],
    ) -> List[Dict[str, Any]]:
        """Mengambil beberapa drama berdasarkan daftar ID."""

        if not show_ids:
            return []

        rows = self._execute_query(
            """
            SELECT
                s.id,
                s.title,
                s.sinopsis,
                s.thumbnail_url,
                s.genre,
                s.is_adult,
                s.series_no,
                s.is_completed,
                s.posted_at,
                s.created_at

            FROM shows s

            WHERE s.id = ANY(%s)
              AND s.is_active = TRUE

            ORDER BY
                s.id ASC
            """,
            (show_ids,),
        )

        return self._format_rows(
            rows,
            [
                "id",
                "title",
                "sinopsis",
                "thumbnail_url",
                "genre",
                "is_adult",
                "series_no",
                "is_completed",
                "posted_at",
                "created_at",
            ],
        )
