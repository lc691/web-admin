"""
Songs Duplicate Repository
==========================

Repository untuk pengecekan lagu duplikat.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor


class SongDuplicateRepository:
    """
    Repository duplicate songs.
    """

    # ==========================================================
    # TITLE EXISTS
    # ==========================================================

    @staticmethod
    def title_exists(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> bool:
        """
        Return True if duplicate title exists
        for the same artist.
        """

        sql = """
            SELECT EXISTS
            (
                SELECT 1
                FROM songs
                WHERE
                    artist_id = %s
                    AND LOWER(TRIM(title))
                        = LOWER(TRIM(%s))
        """

        params: list[object] = [
            artist_id,
            title,
        ]

        if exclude_song_id is not None:
            sql += """
                AND id <> %s
            """
            params.append(exclude_song_id)

        sql += """
            ) AS exists
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(sql, params)
            return cursor.fetchone()["exists"]

    # ==========================================================
    # ISRC EXISTS
    # ==========================================================

    @staticmethod
    def isrc_exists(
        *,
        isrc: str,
        exclude_song_id: int | None = None,
    ) -> bool:
        """
        Return True if ISRC is already assigned
        to another song.

        Empty or NULL ISRC is not treated as a duplicate.
        """

        normalized_isrc = isrc.strip().upper()

        if not normalized_isrc:
            return False

        sql = """
            SELECT EXISTS
            (
                SELECT 1
                FROM songs
                WHERE UPPER(TRIM(isrc)) = %s
        """

        params: list[object] = [normalized_isrc]

        if exclude_song_id is not None:
            sql += """
                AND id <> %s
            """
            params.append(exclude_song_id)

        sql += """
            ) AS exists
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(sql, params)
            return cursor.fetchone()["exists"]

    # ==========================================================
    # GET DUPLICATE BY TITLE
    # ==========================================================

    @staticmethod
    def get(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> dict | None:
        """
        Return duplicate song if exists.
        Includes ISRC in the returned song data.
        """

        sql = """
            SELECT
                id,
                artist_id,
                title,
                status,
                release_date,
                youtube_url,
                isrc
            FROM songs
            WHERE
                artist_id = %s
                AND LOWER(TRIM(title))
                    = LOWER(TRIM(%s))
        """

        params: list[object] = [
            artist_id,
            title,
        ]

        if exclude_song_id is not None:
            sql += """
                AND id <> %s
            """
            params.append(exclude_song_id)

        sql += """
            LIMIT 1
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(sql, params)
            row = cursor.fetchone()
            return dict(row) if row else None

    # ==========================================================
    # ALL TITLE DUPLICATES
    # ==========================================================

    @staticmethod
    def all() -> list[dict]:
        """
        Return all duplicate songs grouped by
        artist and title.
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """
                SELECT
                    artist_id,
                    LOWER(TRIM(title)) AS normalized_title,
                    COUNT(*) AS total
                FROM songs
                GROUP BY
                    artist_id,
                    LOWER(TRIM(title))
                HAVING COUNT(*) > 1
                ORDER BY
                    total DESC,
                    normalized_title
                """
            )

            return [
                dict(row)
                for row in cursor.fetchall()
            ]
