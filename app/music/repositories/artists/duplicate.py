"""
Artist Duplicate Repository
===========================

Repository untuk pengecekan duplikasi Artist.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor


class ArtistDuplicateRepository:

    # ==========================================================
    # NAME EXISTS
    # ==========================================================

    @staticmethod
    def name_exists(
        *,
        channel_id: int,
        name: str,
        exclude_artist_id: int | None = None,
    ) -> bool:
        """
        Return True jika artist dengan nama yang sama
        sudah ada pada channel yang sama.
        """

        sql = """
            SELECT EXISTS
            (
                SELECT 1
                FROM artists
                WHERE
                    channel_id = %s
                    AND LOWER(TRIM(name))
                        = LOWER(TRIM(%s))
        """

        params: list[object] = [
            channel_id,
            name,
        ]

        if exclude_artist_id is not None:

            sql += """
                AND id <> %s
            """

            params.append(
                exclude_artist_id,
            )

        sql += """
            ) AS exists
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                sql,
                params,
            )

            return cursor.fetchone()["exists"]

    # ==========================================================
    # GET BY NAME
    # ==========================================================

    @staticmethod
    def get_by_name(
        *,
        channel_id: int,
        name: str,
    ) -> dict | None:
        """
        Return artist berdasarkan channel dan nama.
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                """
                SELECT
                    id,
                    channel_id,
                    name,
                    created_at,
                    updated_at
                FROM artists
                WHERE
                    channel_id = %s
                    AND LOWER(TRIM(name))
                        = LOWER(TRIM(%s))
                LIMIT 1
                """,
                (
                    channel_id,
                    name,
                ),
            )

            row = cursor.fetchone()

            return dict(row) if row else None
