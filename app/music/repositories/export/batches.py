# """
# Export Batch Repository
# =======================

# Repository untuk pengelolaan export batch.

# Repository hanya bertanggung jawab menjalankan query PostgreSQL.
# """

# from __future__ import annotations

# from app.core.database import get_dict_cursor
# from .usage import save_song_usage_with_connection

# from .types import (
#     ExportBatch,
#     ExportMode,
#     SongRow,
# )

# # ==========================================================
# # CREATE BATCH
# # ==========================================================


# def create_export_batch(
#     *,
#     day: int,
#     mode: ExportMode,
#     target: int,
#     duplicate: int,
#     channel_limit: int,
#     selected_unique: int,
#     excluded_channels: list[int],
# ) -> int:
#     """
#     Create export batch and return batch id.
#     """

#     with get_dict_cursor() as (cursor, conn):
#         cursor.execute(
#             """
#             INSERT INTO song_export_batches
#             (
#                 day,
#                 mode,
#                 target,
#                 duplicate,
#                 channel_limit,
#                 selected_unique,
#                 excluded_channels
#             )
#             VALUES
#             (
#                 %s,
#                 %s,
#                 %s,
#                 %s,
#                 %s,
#                 %s,
#                 %s
#             )
#             RETURNING id
#             """,
#             (
#                 day,
#                 mode,
#                 target,
#                 duplicate,
#                 channel_limit,
#                 selected_unique,
#                 excluded_channels,
#             ),
#         )

#         batch_id = cursor.fetchone()["id"]

#         conn.commit()

#         return batch_id


# # ==========================================================
# # CREATE BATCH ITEMS
# # ==========================================================


# def create_export_batch_items(
#     batch_id: int,
#     songs: list[SongRow],
# ) -> None:
#     """
#     Save exported songs into batch items.
#     """

#     if not songs:
#         return

#     rows = [
#         (
#             batch_id,
#             song["id"],
#             order_index,
#         )
#         for order_index, song in enumerate(songs, start=1)
#     ]

#     with get_dict_cursor() as (cursor, conn):
#         cursor.executemany(
#             """
#             INSERT INTO song_export_batch_items
#             (
#                 batch_id,
#                 song_id,
#                 order_index
#             )
#             VALUES
#             (
#                 %s,
#                 %s,
#                 %s
#             )
#             """,
#             rows,
#         )

#         conn.commit()


# # ==========================================================
# # GET BATCH
# # ==========================================================


# def get_export_batch(
#     batch_id: int,
# ) -> ExportBatch | None:
#     """
#     Return export batch by id.
#     """

#     with get_dict_cursor() as (cursor, _):
#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 day,
#                 mode,
#                 target,
#                 duplicate,
#                 channel_limit,
#                 selected_unique,
#                 excluded_channels,
#                 status,
#                 created_at,
#                 completed_at
#             FROM song_export_batches
#             WHERE id = %s
#             """,
#             (batch_id,),
#         )

#         return cursor.fetchone()


# # ==========================================================
# # GET BATCH BY DAY
# # ==========================================================


# def get_export_batch_by_day(
#     day: int,
#     mode: ExportMode,
# ) -> ExportBatch | None:
#     """
#     Return export batch by day and mode.
#     """

#     with get_dict_cursor() as (cursor, _):
#         cursor.execute(
#             """
#             SELECT
#                 id,
#                 day,
#                 mode,
#                 target,
#                 duplicate,
#                 channel_limit,
#                 selected_unique,
#                 excluded_channels,
#                 status,
#                 created_at,
#                 completed_at
#             FROM song_export_batches
#             WHERE
#                 day = %s
#                 AND mode = %s
#             """,
#             (
#                 day,
#                 mode,
#             ),
#         )

#         return cursor.fetchone()

# def replace_export_batch_items(
#     *,
#     batch_id: int,
#     replacements: list[tuple[int, SongRow]],
#     mode: ExportMode,
#     day: int,
# ) -> None:
#     """
#     Replace non-live songs in an existing batch and
#     save replacement songs into song_usage atomically.

#     replacements:
#         [(order_index, replacement_song), ...]
#     """

#     if not replacements:
#         return

#     with get_dict_cursor() as (cursor, conn):
#         try:
#             # Replace batch items
#             for order_index, song in replacements:
#                 cursor.execute(
#                     """
#                     UPDATE song_export_batch_items
#                     SET song_id = %s
#                     WHERE batch_id = %s
#                       AND order_index = %s
#                     """,
#                     (
#                         song["id"],
#                         batch_id,
#                         order_index,
#                     ),
#                 )

#             # Save replacement songs into usage
#             save_song_usage_with_connection(
#                 cursor,
#                 [song for _, song in replacements],
#                 mode,
#                 day,
#             )

#             conn.commit()

#         except Exception:
#             conn.rollback()
#             raise

# # ==========================================================
# # COMPLETE BATCH
# # ==========================================================


# def complete_export_batch(
#     batch_id: int,
# ) -> None:
#     """
#     Mark batch as completed.
#     """

#     with get_dict_cursor() as (cursor, conn):
#         cursor.execute(
#             """
#             UPDATE song_export_batches
#             SET
#                 status = 'completed',
#                 completed_at = NOW()
#             WHERE id = %s
#             """,
#             (batch_id,),
#         )

#         conn.commit()

# # ==========================================================
# # DELETE BATCH
# # ==========================================================


# def delete_export_batch(
#     batch_id: int,
# ) -> None:
#     """
#     Delete export batch.

#     Batch items will be deleted automatically
#     by ON DELETE CASCADE.
#     """

#     with get_dict_cursor() as (cursor, conn):
#         cursor.execute(
#             """
#             DELETE
#             FROM song_export_batches
#             WHERE id = %s
#             """,
#             (batch_id,),
#         )

#         conn.commit()



"""
Export Batch Repository
=======================

Repository untuk pengelolaan export batch.

Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor
from psycopg2.extras import Json
from .usage import save_song_usage_with_connection

from .types import (
    ExportBatch,
    ExportMode,
    SongRow,
)

# ==========================================================
# CREATE BATCH
# ==========================================================


def create_export_batch(
    *,
    day: int,
    mode: ExportMode,
    target: int,
    duplicate: int,
    channel_limit: int,
    selected_unique: int,
    excluded_channels: list[int],
    selected_labels: list[str],
) -> int:
    """
    Create export batch and return batch id.
    """

    with get_dict_cursor() as (cursor, conn):
        cursor.execute(
            """
            INSERT INTO song_export_batches
            (
                day,
                mode,
                target,
                duplicate,
                channel_limit,
                selected_unique,
                excluded_channels,
                selected_labels
            )
            VALUES
            (
                %s, %s, %s, %s, %s, %s, %s, %s
            )
            RETURNING id
            """,
            (
                day,
                mode,
                target,
                duplicate,
                channel_limit,
                selected_unique,
                Json(excluded_channels),
                Json(selected_labels),
            ),
        )

        batch_id = cursor.fetchone()["id"]
        conn.commit()

        return batch_id


# ==========================================================
# CREATE BATCH ITEMS
# ==========================================================


def create_export_batch_items(
    batch_id: int,
    songs: list[SongRow],
) -> None:
    """
    Save exported songs into batch items.
    """

    if not songs:
        return

    rows = [
        (
            batch_id,
            song["id"],
            order_index,
        )
        for order_index, song in enumerate(songs, start=1)
    ]

    with get_dict_cursor() as (cursor, conn):
        cursor.executemany(
            """
            INSERT INTO song_export_batch_items
            (
                batch_id,
                song_id,
                order_index
            )
            VALUES (%s, %s, %s)
            """,
            rows,
        )

        conn.commit()


# ==========================================================
# GET BATCH
# ==========================================================


def get_export_batch(
    batch_id: int,
) -> ExportBatch | None:
    """
    Return export batch by id.
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            SELECT
                id,
                day,
                mode,
                target,
                duplicate,
                channel_limit,
                selected_unique,
                excluded_channels,
                selected_labels,
                status,
                created_at,
                completed_at
            FROM song_export_batches
            WHERE id = %s
            """,
            (batch_id,),
        )

        return cursor.fetchone()


# ==========================================================
# GET BATCH BY DAY
# ==========================================================


def get_export_batch_by_day(
    day: int,
    mode: ExportMode,
) -> ExportBatch | None:
    """
    Return export batch by day and mode.
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            SELECT
                id,
                day,
                mode,
                target,
                duplicate,
                channel_limit,
                selected_unique,
                excluded_channels,
                selected_labels,
                status,
                created_at,
                completed_at
            FROM song_export_batches
            WHERE
                day = %s
                AND mode = %s
            """,
            (
                day,
                mode,
            ),
        )

        return cursor.fetchone()


# ==========================================================
# REPLACE BATCH ITEMS
# ==========================================================


def replace_export_batch_items(
    *,
    batch_id: int,
    replacements: list[tuple[int, SongRow]],
    mode: ExportMode,
    day: int,
) -> None:
    """
    Replace non-live songs in an existing batch and save
    replacement songs into song_usage atomically.

    replacements:
        [(order_index, replacement_song), ...]
    """

    if not replacements:
        return

    with get_dict_cursor() as (cursor, conn):
        try:
            for order_index, song in replacements:
                cursor.execute(
                    """
                    UPDATE song_export_batch_items
                    SET song_id = %s
                    WHERE batch_id = %s
                      AND order_index = %s
                    """,
                    (
                        song["id"],
                        batch_id,
                        order_index,
                    ),
                )

            save_song_usage_with_connection(
                cursor,
                [song for _, song in replacements],
                mode,
                day,
            )

            conn.commit()

        except Exception:
            conn.rollback()
            raise


# ==========================================================
# COMPLETE BATCH
# ==========================================================


def complete_export_batch(
    batch_id: int,
) -> None:
    """
    Mark batch as completed.
    """

    with get_dict_cursor() as (cursor, conn):
        cursor.execute(
            """
            UPDATE song_export_batches
            SET
                status = 'completed',
                completed_at = NOW()
            WHERE id = %s
            """,
            (batch_id,),
        )

        conn.commit()


# ==========================================================
# DELETE BATCH
# ==========================================================


def delete_export_batch(
    batch_id: int,
) -> None:
    """
    Delete export batch.

    Batch items will be deleted automatically
    by ON DELETE CASCADE.
    """

    with get_dict_cursor() as (cursor, conn):
        cursor.execute(
            """
            DELETE
            FROM song_export_batches
            WHERE id = %s
            """,
            (batch_id,),
        )

        conn.commit()
