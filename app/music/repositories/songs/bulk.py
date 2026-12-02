"""
Songs Bulk Repository
=====================

Repository untuk operasi massal pada Songs.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from datetime import date

from app.core.database import get_dict_cursor

from .types import SongStatus


class SongBulkRepository:
    """
    Repository bulk songs.
    """

    # ==========================================================
    # UPDATE STATUS
    # ==========================================================

    @staticmethod
    def update_status(
        song_ids: list[int],
        status: SongStatus,
    ) -> int:
        """
        Update status for multiple songs.
        """

        if not song_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    status = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    status,
                    song_ids,
                ),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected

    # ==========================================================
    # DELETE
    # ==========================================================

    @staticmethod
    def delete(
        song_ids: list[int],
    ) -> int:
        """
        Delete multiple songs.
        """

        if not song_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                DELETE
                FROM songs
                WHERE
                    id = ANY(%s)
                """,
                (song_ids,),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected

    # ==========================================================
    # UPDATE ARTIST
    # ==========================================================

    @staticmethod
    def update_artist(
        song_ids: list[int],
        artist_id: int,
    ) -> int:
        """
        Move multiple songs to another artist.
        """

        if not song_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    artist_id = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    artist_id,
                    song_ids,
                ),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected

    # ==========================================================
    # UPDATE RELEASE DATE
    # ==========================================================

    @staticmethod
    def update_release_date(
        song_ids: list[int],
        release_date: date | None,
    ) -> int:
        """
        Update release date for multiple songs.
        """

        if not song_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    release_date = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    release_date,
                    song_ids,
                ),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected

    # ==========================================================
    # UPDATE YOUTUBE URL
    # ==========================================================

    @staticmethod
    def update_youtube_url(
        song_ids: list[int],
        youtube_url: str | None,
    ) -> int:
        """
        Update YouTube URL for multiple songs.
        """

        if not song_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    youtube_url = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    youtube_url,
                    song_ids,
                ),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected

    # ==========================================================
    # UPDATE ISRC
    # ==========================================================

    @staticmethod
    def update_isrc(
        song_ids: list[int],
        isrc: str | None,
    ) -> int:
        """
        Update ISRC for multiple songs.

        ISRC normalization is applied before saving.
        Pass None or an empty string to clear ISRC.
        Unique violations are enforced by the database index.
        """

        if not song_ids:
            return 0

        normalized_isrc = (
            isrc.strip().upper()
            if isrc and isrc.strip()
            else None
        )

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    isrc = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    normalized_isrc,
                    song_ids,
                ),
            )

            affected = cursor.rowcount
            conn.commit()
            return affected
