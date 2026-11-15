"""
Export Usage Repository
=======================

Repository untuk pengelolaan song_usage.

Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .types import (
    ExportMode,
    SongRow,
)

# ==========================================================
# SAVE SONG USAGE
# ==========================================================


def save_song_usage(
    songs: list[SongRow],
    mode: ExportMode,
    day: int,
) -> None:
    """
    Save exported songs into song_usage.
    """

    if not songs:
        return

    values = [
        (
            song["id"],
            day,
            mode,
        )
        for song in songs
    ]

    with get_dict_cursor() as (cursor, conn):
        cursor.executemany(
            """
            INSERT INTO song_usage
            (
                song_id,
                day,
                mode
            )
            VALUES
            (
                %s,
                %s,
                %s
            )
            ON CONFLICT (song_id, mode)
            DO UPDATE SET
                day = EXCLUDED.day,
                used_at = CURRENT_TIMESTAMP
            """,
            values,
        )

        conn.commit()

def save_song_usage_with_connection(
    cursor,
    songs: list[SongRow],
    mode: ExportMode,
    day: int,
) -> None:
    """
    Save song usage using an existing database cursor.

    Transaction is controlled by the caller.
    """

    if not songs:
        return

    values = [
        (
            song["id"],
            day,
            mode,
        )
        for song in songs
    ]

    cursor.executemany(
        """
        INSERT INTO song_usage
        (
            song_id,
            day,
            mode
        )
        VALUES
        (
            %s,
            %s,
            %s
        )
        ON CONFLICT (song_id, mode)
        DO UPDATE SET
            day = EXCLUDED.day,
            used_at = CURRENT_TIMESTAMP
        """,
        values,
    )

# ==========================================================
# RESET SONG USAGE
# ==========================================================


# def reset_song_usage(
#     mode: ExportMode,
# ) -> None:
#     """
#     Reset song usage for a specific export mode.
#     """

#     with get_dict_cursor() as (cursor, conn):
#         cursor.execute(
#             """
#             DELETE
#             FROM song_usage
#             WHERE mode = %s
#             """,
#             (mode,),
#         )

#         conn.commit()


def reset_song_usage(
    mode: ExportMode,
) -> None:
    """
    Hapus riwayat penggunaan yang sudah melewati cooldown.
    Riwayat yang masih aktif tidak boleh dihapus.
    """

    with get_dict_cursor() as (cursor, conn):
        cursor.execute(
            """
            DELETE FROM song_usage
            WHERE mode = %s
              AND used_at < NOW() - INTERVAL '5 days'
            """,
            (mode,),
        )

        conn.commit()
