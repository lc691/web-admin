"""
Artists Bulk Repository
=======================

Repository untuk operasi massal pada Artists.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor


class ArtistBulkRepository:
    """
    Repository bulk artists.
    """

    # ==========================================================
    # UPDATE CHANNEL
    # ==========================================================

    @staticmethod
    def update_channel(
        artist_ids: list[int],
        channel_id: int,
    ) -> int:
        """
        Move multiple artists to another channel.
        """

        if not artist_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE artists
                SET
                    channel_id = %s,
                    updated_at = NOW()
                WHERE
                    id = ANY(%s)
                """,
                (
                    channel_id,
                    artist_ids,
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
        artist_ids: list[int],
    ) -> int:
        """
        Delete multiple artists.
        """

        if not artist_ids:
            return 0

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                DELETE
                FROM artists
                WHERE
                    id = ANY(%s)
                """,
                (artist_ids,),
            )

            affected = cursor.rowcount

            conn.commit()

            return affected
