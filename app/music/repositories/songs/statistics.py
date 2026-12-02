"""
Songs Statistics Repository
===========================

Repository untuk statistik Songs.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .filters import SongFilterRepository
from .types import SongFilters


class SongStatisticsRepository:
    """
    Repository statistik Songs.
    """

    # ==========================================================
    # STATISTICS
    # ==========================================================

    @staticmethod
    def _statistics(
        where_sql: str = "",
        params: list | None = None,
    ) -> dict:
        """
        Execute statistics query.
        """

        params = params or []

        sql = f"""
            SELECT
                COUNT(*) AS total,

                COUNT(*) FILTER (
                    WHERE s.status = 'draft'
                ) AS draft,

                COUNT(*) FILTER (
                    WHERE s.status = 'review'
                ) AS review,

                COUNT(*) FILTER (
                    WHERE s.status = 'approved'
                ) AS approved,

                COUNT(*) FILTER (
                    WHERE s.status = 'live'
                ) AS live,

                COUNT(*) FILTER (
                    WHERE s.status = 'take_down'
                ) AS take_down,

                COUNT(*) FILTER (
                    WHERE s.status = 'topic'
                ) AS topic,

                COUNT(*) FILTER (
                    WHERE s.status = 'no_ads'
                ) AS no_ads,

                COUNT(*) FILTER (
                    WHERE NULLIF(TRIM(s.isrc), '') IS NOT NULL
                ) AS with_isrc,

                COUNT(*) FILTER (
                    WHERE NULLIF(TRIM(s.isrc), '') IS NULL
                ) AS without_isrc

            FROM songs s

            JOIN artists a
                ON a.id = s.artist_id

            JOIN channels c
                ON c.id = a.channel_id

            {where_sql}
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(sql, params)
            return dict(cursor.fetchone())

    # ==========================================================
    # ALL
    # ==========================================================

    @classmethod
    def all(
        cls,
    ) -> dict:
        """
        Return statistics.
        """

        return cls._statistics()

    # ==========================================================
    # BY CHANNEL
    # ==========================================================

    @classmethod
    def by_channel(
        cls,
        channel_id: int,
    ) -> dict:
        """
        Statistics by channel.
        """

        return cls._statistics(
            where_sql="""
                WHERE
                    a.channel_id = %s
            """,
            params=[
                channel_id,
            ],
        )

    # ==========================================================
    # BY ARTIST
    # ==========================================================

    @classmethod
    def by_artist(
        cls,
        artist_id: int,
    ) -> dict:
        """
        Statistics by artist.
        """

        return cls._statistics(
            where_sql="""
                WHERE
                    s.artist_id = %s
            """,
            params=[
                artist_id,
            ],
        )

    # ==========================================================
    # FILTERED
    # ==========================================================

    @classmethod
    def filtered(
        cls,
        filters: SongFilters,
    ) -> dict:
        """
        Statistics using filters.
        """

        where_sql, params = SongFilterRepository.build(filters)

        return cls._statistics(
            where_sql=where_sql,
            params=params,
        )

    # ==========================================================
    # STATUS DISTRIBUTION
    # ==========================================================

    @staticmethod
    def status() -> list[dict]:
        """
        Return status distribution.
        """

        sql = """
            SELECT
                status,
                COUNT(*) AS total
            FROM songs
            GROUP BY status
            ORDER BY status
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(sql)

            return [
                dict(row)
                for row in cursor.fetchall()
            ]
