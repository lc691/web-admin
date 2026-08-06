"""
Artist Statistics Repository
============================

Repository untuk statistik Artists.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .filter import ArtistFilterRepository
from .types import ArtistFilters


class ArtistStatisticsRepository:
    """
    Repository statistik Artists.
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

                COUNT(DISTINCT a.id) AS total,

                COUNT(DISTINCT a.id) FILTER (
                    WHERE EXISTS (
                        SELECT 1
                        FROM songs s
                        WHERE s.artist_id = a.id
                    )
                ) AS with_songs,

                COUNT(DISTINCT a.id) FILTER (
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM songs s
                        WHERE s.artist_id = a.id
                    )
                ) AS without_songs,

                COUNT(DISTINCT s.id) AS total_songs,

                COALESCE(
                    ROUND(
                        AVG(song_counts.song_count),
                        2
                    ),
                    0
                ) AS average_songs

            FROM artists a

            JOIN channels c
                ON c.id = a.channel_id

            LEFT JOIN songs s
                ON s.artist_id = a.id

            LEFT JOIN (
                SELECT
                    artist_id,
                    COUNT(*) AS song_count
                FROM songs
                GROUP BY artist_id
            ) song_counts
                ON song_counts.artist_id = a.id

            {where_sql}
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                params,
            )

            return dict(
                cursor.fetchone(),
            )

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
    # FILTERED
    # ==========================================================

    @classmethod
    def filtered(
        cls,
        filters: ArtistFilters,
    ) -> dict:
        """
        Statistics using filters.
        """

        where_sql, params = ArtistFilterRepository.build(
            filters,
        )

        return cls._statistics(
            where_sql=where_sql,
            params=params,
        )
