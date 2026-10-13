"""
Songs Search Repository
=======================

Repository untuk pencarian Songs.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .filters import SongFilterRepository
from .types import (
    SongFilters,
    SongListResult,
    SongRow,
)


class SongSearchRepository:
    """
    Repository pencarian Songs.
    """

    # ==========================================================
    # SEARCH
    # ==========================================================

    @classmethod
    def search(
        cls,
        *,
        filters: SongFilters,
        start: int,
        length: int,
        order_by: str = "s.id",
        descending: bool = True,
    ) -> SongListResult:
        """
        Search songs.
        """

        return {
            "total": cls.count_all(),
            "filtered": cls.count_filtered(
                filters,
            ),
            "songs": cls.fetch(
                filters=filters,
                start=start,
                length=length,
                order_by=order_by,
                descending=descending,
            ),
        }

    # ==========================================================
    # FETCH
    # ==========================================================

    @staticmethod
    def fetch(
        *,
        filters: SongFilters,
        start: int,
        length: int,
        order_by: str,
        descending: bool,
    ) -> list[SongRow]:
        """
        Fetch songs.
        """

        where_sql, params = SongFilterRepository.build(
            filters,
        )

        direction = (
            "DESC"
            if descending
            else "ASC"
        )

        sql = f"""
            SELECT
                s.id,
                s.title,

                a.id AS artist_id,
                a.name AS artist_name,

                c.id AS channel_id,
                c.name AS channel_name,

                s.status,
                s.release_date,
                s.youtube_url

            FROM songs s

            JOIN artists a
                ON a.id = s.artist_id

            JOIN channels c
                ON c.id = a.channel_id

            {where_sql}

            ORDER BY
                {order_by}
                {direction}

            LIMIT %s
            OFFSET %s
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                [
                    *params,
                    length,
                    start,
                ],
            )

            return [
                dict(row)
                for row in cursor.fetchall()
            ]

    # ==========================================================
    # COUNT ALL
    # ==========================================================

    @staticmethod
    def count_all() -> int:
        """
        Count all songs.
        """

        sql = """
            SELECT
                COUNT(*) AS total
            FROM songs
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(sql)

            return cursor.fetchone()["total"]

    # ==========================================================
    # COUNT FILTERED
    # ==========================================================

    @staticmethod
    def count_filtered(
        filters: SongFilters,
    ) -> int:
        """
        Count filtered songs.
        """

        where_sql, params = SongFilterRepository.build(
            filters,
        )

        sql = f"""
            SELECT
                COUNT(*) AS total

            FROM songs s

            JOIN artists a
                ON a.id = s.artist_id

            JOIN channels c
                ON c.id = a.channel_id

            {where_sql}
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                params,
            )

            return cursor.fetchone()["total"]
