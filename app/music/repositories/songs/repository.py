"""
Songs Repository
================

Repository untuk operasi CRUD lagu.

Repository hanya bertanggung jawab menjalankan
query PostgreSQL.
"""

from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import DictCursor

from app.music.repositories.importer.types import ImportItem

from app.core.database import get_dict_cursor

from .types import (
    CreateSong,
    SongDetail,
    SongRow,
    UpdateSong,
)


class SongRepository:

    # ==========================================================
    # GET SONG
    # ==========================================================

    @staticmethod
    def detail(
        song_id: int,
    ) -> SongDetail | None:
        """
        Return song detail.
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """
                SELECT
                    s.id,
                    s.title,

                    s.artist_id,
                    a.name AS artist,

                    c.id AS channel_id,
                    c.name AS channel,

                    s.status,
                    s.release_date,
                    s.youtube_url,
                    s.isrc,

                    s.created_at,
                    s.updated_at

                FROM songs s

                JOIN artists a
                    ON s.artist_id = a.id

                JOIN channels c
                    ON a.channel_id = c.id

                WHERE s.id = %s
                """,
                (song_id,),
            )

            row = cursor.fetchone()

            return dict(row) if row else None

    # ==========================================================
    # GET SONG BY ARTIST + TITLE
    # ==========================================================

    @staticmethod
    def get_by_artist_and_title(
        *,
        artist_id: int,
        title: str,
    ) -> SongDetail | None:
        """
        Return song by artist and title.
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """
                SELECT
                    id,
                    artist_id,
                    title,
                    status,
                    release_date,
                    youtube_url,
                    isrc,
                    created_at,
                    updated_at
                FROM songs
                WHERE
                    artist_id = %s
                    AND LOWER(TRIM(title))
                        = LOWER(TRIM(%s))
                LIMIT 1
                """,
                (
                    artist_id,
                    title,
                ),
            )

            row = cursor.fetchone()

            return dict(row) if row else None

    # ==========================================================
    # GET SONGS BY ARTIST
    # ==========================================================

    @staticmethod
    def get_by_artist(
        artist_id: int,
    ) -> list[SongRow]:
        """
        Return all songs for an artist.
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """
                SELECT
                    id,
                    title,
                    status,
                    release_date,
                    youtube_url,
                    isrc,
                    created_at,
                    updated_at
                FROM songs
                WHERE artist_id = %s
                ORDER BY
                    created_at DESC,
                    id DESC
                """,
                (artist_id,),
            )

            return [dict(row) for row in cursor.fetchall()]

    # ==========================================================
    # CREATE SONG
    # ==========================================================

    @staticmethod
    def create(
        data: CreateSong,
    ) -> int:
        """
        Create new song.
        """

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                INSERT INTO songs
                (
                    artist_id,
                    title,
                    status,
                    release_date,
                    youtube_url,
                    isrc
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                RETURNING id
                """,
                (
                    data["artist_id"],
                    data["title"],
                    data["status"],
                    data["release_date"],
                    data["youtube_url"],
                    data.get("isrc"),
                ),
            )

            song_id = cursor.fetchone()["id"]

            conn.commit()

            return song_id

    # ==========================================================
    # UPDATE SONG
    # ==========================================================

    @staticmethod
    def update(
        song_id: int,
        data: UpdateSong,
    ) -> None:
        """
        Update song.
        """

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                UPDATE songs
                SET
                    artist_id = %s,
                    title = %s,
                    status = %s,
                    release_date = %s,
                    youtube_url = %s,
                    isrc = %s,
                    updated_at = NOW()
                WHERE id = %s
                """,
                (
                    data["artist_id"],
                    data["title"],
                    data["status"],
                    data["release_date"],
                    data["youtube_url"],
                    data.get("isrc"),
                    song_id,
                ),
            )

            conn.commit()

    # ==========================================================
    # DELETE SONG
    # ==========================================================

    @staticmethod
    def delete(
        song_id: int,
    ) -> None:
        """
        Delete song.
        """

        with get_dict_cursor() as (cursor, conn):
            cursor.execute(
                """
                DELETE
                FROM songs
                WHERE id = %s
                """,
                (song_id,),
            )

            conn.commit()

    # ==========================================================
    # SONG EXISTS
    # ==========================================================

    @staticmethod
    def exists(
        song_id: int,
    ) -> bool:
        """
        Return True if song exists.
        """

        with get_dict_cursor() as (cursor, _):
            cursor.execute(
                """
                SELECT EXISTS
                (
                    SELECT 1
                    FROM songs
                    WHERE id = %s
                ) AS exists
                """,
                (song_id,),
            )

            return cursor.fetchone()["exists"]

    # ==========================================================
    # SONG TITLE EXISTS
    # ==========================================================

    @staticmethod
    def title_exists(
        *,
        artist_id: int,
        title: str,
        exclude_song_id: int | None = None,
    ) -> bool:
        """
        Return True if song title already exists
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
    # EXISTING MAP
    # ==========================================================

    @staticmethod
    def get_existing_map(
        cursor: DictCursor,
        songs: Sequence[ImportItem],
    ) -> dict[tuple[int, str], int]:
        """
        Return mapping:

            (
                artist_id,
                title.casefold(),
            ) -> song_id
        """

        if not songs:
            return {}

        artist_ids = sorted(
            {
                song.artist_id
                for song in songs
            }
        )

        cursor.execute(
            """
            SELECT
                id,
                artist_id,
                title
            FROM songs
            WHERE artist_id = ANY(%s)
            """,
            (
                artist_ids,
            ),
        )

        rows = cursor.fetchall()

        existing: dict[
            tuple[int, str],
            int,
        ] = {}

        for row in rows:

            existing[
                (
                    row["artist_id"],
                    row["title"].casefold(),
                )
            ] = row["id"]

        return existing

    @staticmethod
    def get_existing_title_map(
        cursor: DictCursor,
        titles: Sequence[str],
    ) -> dict[str, int]:
        """
        Return mapping:

            title.casefold() -> song_id
        """

        if not titles:
            return {}

        cursor.execute(
            """
            SELECT
                id,
                title
            FROM songs
            WHERE LOWER(title) = ANY(%s)
            """,
            (
                [
                    title.casefold()
                    for title in titles
                ],
            ),
        )

        return {
            row["title"].casefold(): row["id"]
            for row in cursor.fetchall()
        }
