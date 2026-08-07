"""
Artist Repository
=================

Repository untuk operasi CRUD Artist.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .types import (
    ArtistDetail,
    ArtistRow,
    CreateArtist,
    UpdateArtist,
)


class ArtistRepository:

    # ==========================================================
    # OPTIONS
    # ==========================================================

    @staticmethod
    def options(
        cursor,
    ) -> list[dict]:
        """
        Return artist options.
        """

        cursor.execute(
            """
            SELECT
                a.id,
                a.name,
                a.channel_id
            FROM artists a
            ORDER BY
                a.name
            """
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================================
    # OPTIONS BY CHANNEL
    # ==========================================================

    @staticmethod
    def options_by_channel(
        cursor,
        channel_id: int,
    ) -> list[dict]:
        """
        Return artist options by channel.
        """

        cursor.execute(
            """
            SELECT
                a.id,
                a.name
            FROM artists a
            WHERE
                a.channel_id = %s
            ORDER BY
                a.name
            """,
            (
                channel_id,
            ),
        )

        return [
            dict(row)
            for row in cursor.fetchall()
        ]

    # ==========================================================
    # DETAIL
    # ==========================================================

    @staticmethod
    def detail(
        artist_id: int,
    ) -> ArtistDetail | None:
        """
        Return artist detail.
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                """
                SELECT
                    a.id,
                    a.name,

                    c.id   AS channel_id,
                    c.name AS channel_name,
                    c.vermuk AS channel_vermuk,

                    (
                        SELECT COUNT(*)
                        FROM songs s
                        WHERE s.artist_id = a.id
                    ) AS song_count,

                    (
                        SELECT COUNT(*)
                        FROM songs s
                        WHERE
                            s.artist_id = a.id
                            AND s.status = 'live'
                    ) AS uploaded_songs,

                    (
                        SELECT COUNT(*)
                        FROM songs s
                        WHERE
                            s.artist_id = a.id
                            AND s.status IN ('review', 'approved')
                    ) AS pending_songs,

                    (
                        SELECT COUNT(*)
                        FROM songs s
                        WHERE
                            s.artist_id = a.id
                            AND s.status = 'take_down'
                    ) AS takedown_songs,

                    a.created_at,
                    a.updated_at

                FROM artists a

                JOIN channels c
                    ON c.id = a.channel_id

                WHERE a.id = %s
                """,
                (artist_id,),
            )

            row = cursor.fetchone()

            return dict(row) if row else None

    # ==========================================================
    # EXISTS
    # ==========================================================

    @staticmethod
    def exists(
        artist_id: int,
    ) -> bool:
        """
        Return True if artist exists.
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                """
                SELECT EXISTS
                (
                    SELECT 1
                    FROM artists
                    WHERE id = %s
                ) AS exists
                """,
                (artist_id,),
            )

            return cursor.fetchone()["exists"]

    # ==========================================================
    # GET BY CHANNEL
    # ==========================================================

    @staticmethod
    def get_by_channel(
        channel_id: int,
    ) -> list[ArtistRow]:
        """
        Return artists by channel.
        """

        with get_dict_cursor() as (cursor, _):

            cursor.execute(
                """
                SELECT
                    id,
                    name,
                    channel_id,
                    created_at,
                    updated_at
                FROM artists
                WHERE channel_id = %s
                ORDER BY
                    name ASC
                """,
                (channel_id,),
            )

            return [
                dict(row)
                for row in cursor.fetchall()
            ]

    @staticmethod
    def get_by_channel_and_name(
        cursor,
        channel_id: int,
        name: str,
    ):
        cursor.execute(
            """
            SELECT
                id,
                name
            FROM artists
            WHERE
                channel_id = %s
            AND LOWER(name) = LOWER(%s)
            LIMIT 1
            """,
            (
                channel_id,
                name,
            ),
        )

        row = cursor.fetchone()

        return dict(row) if row else None

    @staticmethod
    def get_by_channel_names(
        cursor,
        channel_id: int,
        names: list[str],
    ) -> dict[str, int]:

        if not names:
            return {}

        cursor.execute(
            """
            SELECT
                id,
                name
            FROM artists
            WHERE
                channel_id = %s
            AND LOWER(name) = ANY(%s)
            """,
            (
                channel_id,
                names,
            ),
        )

        return {
            row["name"].casefold(): row["id"]
            for row in cursor.fetchall()
        }

    # ==========================================================
    # CREATE
    # ==========================================================

    @staticmethod
    def create(
        data: CreateArtist,
    ) -> int:
        """
        Create artist.
        """

        with get_dict_cursor() as (cursor, conn):

            cursor.execute(
                """
                INSERT INTO artists
                (
                    channel_id,
                    name
                )
                VALUES
                (
                    %s,
                    %s
                )
                RETURNING id
                """,
                (
                    data["channel_id"],
                    data["name"],
                ),
            )

            artist_id = cursor.fetchone()["id"]

            conn.commit()

            return artist_id

    @staticmethod
    def create_with_cursor(
        cursor,
        channel_id: int,
        name: str,
    ) -> int:

        cursor.execute(
            """
            INSERT INTO artists
            (
                channel_id,
                name
            )
            VALUES
            (
                %s,
                %s
            )
            RETURNING id
            """,
            (
                channel_id,
                name,
            ),
        )

        return cursor.fetchone()["id"]
    # ==========================================================
    # UPDATE
    # ==========================================================

    @staticmethod
    def update(
        artist_id: int,
        data: UpdateArtist,
    ) -> None:
        """
        Update artist.
        """

        with get_dict_cursor() as (cursor, conn):

            cursor.execute(
                """
                UPDATE artists
                SET
                    channel_id = %s,
                    name = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    data["channel_id"],
                    data["name"],
                    artist_id,
                ),
            )

            conn.commit()

    # ==========================================================
    # DELETE
    # ==========================================================

    @staticmethod
    def delete(
        artist_id: int,
    ) -> None:
        """
        Delete artist.
        """

        with get_dict_cursor() as (cursor, conn):

            cursor.execute(
                """
                DELETE
                FROM artists
                WHERE id = %s
                """,
                (artist_id,),
            )

            conn.commit()
