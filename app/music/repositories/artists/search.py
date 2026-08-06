"""
Artist Search Repository
========================

Repository untuk pencarian Artist.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .filter import ArtistFilterRepository
from .types import (
    ArtistFilters,
    ArtistListResult,
)


class ArtistSearchRepository:

    # ==========================================================
    # SEARCH
    # ==========================================================

    @staticmethod
    def search(
        *,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_by: str = "a.id",
        descending: bool = True,
    ) -> ArtistListResult:
        """
        Search artists.
        """

        where_sql, where_params = (
            ArtistFilterRepository.build_where_clause(
                filters,
            )
        )

        having_sql, having_params = (
            ArtistFilterRepository.build_having_clause(
                filters,
            )
        )

        direction = "DESC" if descending else "ASC"

        sql = f"""
            SELECT
                a.id,
                a.name,

                a.channel_id,
                c.name AS channel_name,
                c.vermuk AS channel_vermuk,

                COUNT(DISTINCT s.id) AS song_count,

                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN (
                        'released',
                        'topic',
                        'live',
                        'no_ads'
                    )
                ) AS uploaded_songs,

                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN (
                        'draft',
                        'review',
                        'approved',
                        'scheduled',
                        'unreleased'
                    )
                ) AS pending_songs,

                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status = 'take_down'
                ) AS takedown_songs,

                a.created_at,
                a.updated_at

            FROM artists a

            JOIN channels c
                ON c.id = a.channel_id

            LEFT JOIN songs s
                ON s.artist_id = a.id

            {where_sql}

            GROUP BY
                a.id,
                c.id

            {having_sql}

            ORDER BY
                {order_by} {direction}

            LIMIT %s
            OFFSET %s
        """

        params = (
            where_params
            + having_params
            + [length, start]
        )

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                params,
            )

            artists = [
                dict(row)
                for row in cursor.fetchall()
            ]

            return {
                "total": ArtistSearchRepository.count_total(),
                "filtered": ArtistSearchRepository.count_filtered(
                    filters,
                ),
                "artists": artists,
            }

    # ==========================================================
    # DATATABLE
    # ==========================================================

    @staticmethod
    def datatable(
        *,
        draw: int,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> dict:
        """
        DataTable response.
        """

        order_by, descending = (
            ArtistFilterRepository.order_by(
                order_column,
                order_dir,
            )
        )

        result = ArtistSearchRepository.search(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
        )

        return {
            "draw": draw,
            "recordsTotal": result["total"],
            "recordsFiltered": result["filtered"],
            "data": result["artists"],
        }

    # ==========================================================
    # COUNT TOTAL
    # ==========================================================

    @staticmethod
    def count_total() -> int:
        """
        Return total artists.
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                """
                SELECT COUNT(*)
                AS total
                FROM artists
                """
            )

            return cursor.fetchone()["total"]

    # ==========================================================
    # COUNT FILTERED
    # ==========================================================

    @staticmethod
    def count_filtered(
        filters: ArtistFilters,
    ) -> int:
        """
        Return filtered count.
        """

        where_sql, where_params = (
            ArtistFilterRepository.build_where_clause(
                filters,
            )
        )

        having_sql, having_params = (
            ArtistFilterRepository.build_having_clause(
                filters,
            )
        )

        sql = f"""
            SELECT COUNT(*)
            AS total
            FROM
            (
                SELECT
                    a.id

                FROM artists a

                JOIN channels c
                    ON c.id = a.channel_id

                LEFT JOIN songs s
                    ON s.artist_id = a.id

                {where_sql}

                GROUP BY
                    a.id

                {having_sql}

            ) x
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                where_params + having_params,
            )

            return cursor.fetchone()["total"]
