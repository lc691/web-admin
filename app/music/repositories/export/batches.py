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
    selected_labels: list[dict],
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


# def replace_export_batch_items(
#     *,
#     batch_id: int,
#     replacements: list[tuple[int, SongRow]],
#     mode: ExportMode,
#     day: int,
# ) -> None:
#     """
#     Replace non-live songs in an existing batch and save
#     replacement songs into song_usage atomically.

#     replacements:
#         [(order_index, replacement_song), ...]
#     """

#     if not replacements:
#         return

#     with get_dict_cursor() as (cursor, conn):
#         try:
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


def replace_export_batch_items(
    *,
    batch_id: int,
    replacements: list[tuple[int, SongRow]],
    mode: ExportMode,
    day: int,
) -> int | None:
    """Replace songs and record one refill-run identifier for this invocation."""

    if not replacements:
        return None

    expected_status = {
        "normal": "live",
        "clean": "live",
        "blacklist": "live",
        "topic": "topic",
        "no_ads": "no_ads",
    }.get(mode)

    if expected_status is None:
        raise ValueError(f"Mode export tidak dikenal: {mode}")

    with get_dict_cursor() as (cursor, conn):
        try:
            # Lock batch agar dua refill bersamaan tidak mendapat nomor run sama.
            cursor.execute(
                """
                SELECT id
                FROM song_export_batches
                WHERE id = %s
                FOR UPDATE
                """,
                (batch_id,),
            )
            if not cursor.fetchone():
                raise ValueError(f"Batch {batch_id} tidak ditemukan.")

            # ======================================================
            # VALIDASI DUPLIKASI REPLACEMENT
            # ======================================================

            replacement_song_ids = [
                song["id"]
                for _, song in replacements
            ]

            replacement_order_indexes = [
                order_index
                for order_index, _ in replacements
            ]

            # Satu lagu tidak boleh dipakai untuk beberapa posisi replacement.
            if len(replacement_song_ids) != len(set(replacement_song_ids)):
                raise ValueError(
                    "Replacement dibatalkan: terdapat ID lagu pengganti "
                    "yang sama pada beberapa posisi."
                )

            # Satu posisi batch tidak boleh diproses lebih dari sekali.
            if len(replacement_order_indexes) != len(set(replacement_order_indexes)):
                raise ValueError(
                    "Replacement dibatalkan: terdapat order_index yang sama."
                )

            # Lagu pengganti tidak boleh sudah berada di posisi lain
            # dalam batch yang sedang diperbaiki.
            cursor.execute(
                """
                SELECT song_id
                FROM song_export_batch_items
                WHERE batch_id = %s
                AND song_id = ANY(%s)
                """,
                (batch_id, replacement_song_ids),
            )

            existing_replacement_ids = {
                row["song_id"]
                for row in cursor.fetchall()
            }

            if existing_replacement_ids:
                raise ValueError(
                    "Replacement dibatalkan: lagu pengganti sudah terdapat "
                    f"dalam batch {batch_id}. "
                    f"ID lagu: {sorted(existing_replacement_ids)}"
                )

            cursor.execute(
                """
                INSERT INTO song_export_refill_runs
                    (batch_id, run_number, total_replaced)
                SELECT
                    %s,
                    COALESCE(MAX(run_number), 0) + 1,
                    %s
                FROM song_export_refill_runs
                WHERE batch_id = %s
                RETURNING id, run_number
                """,
                (batch_id, len(replacements), batch_id),
            )
            refill_run = cursor.fetchone()
            refill_run_id = refill_run["id"]

            for order_index, song in replacements:
                cursor.execute(
                    """
                    INSERT INTO song_export_replacements
                    (
                        batch_id,
                        refill_run_id,
                        order_index,
                        old_song_id,
                        new_song_id,
                        old_title,
                        old_artist_name,
                        old_channel_name,
                        old_youtube_url,
                        old_status,
                        replacement_reason
                    )
                    SELECT
                        bi.batch_id,
                        %s,
                        bi.order_index,
                        bi.song_id,
                        %s,
                        s.title,
                        a.name,
                        c.name,
                        s.youtube_url,
                        s.status,
                        %s
                    FROM song_export_batch_items bi
                    JOIN songs s ON s.id = bi.song_id
                    JOIN artists a ON a.id = s.artist_id
                    JOIN channels c ON c.id = a.channel_id
                    WHERE bi.batch_id = %s
                      AND bi.order_index = %s
                    RETURNING id
                    """,
                    (
                        refill_run_id,
                        song["id"],
                        f"status_mismatch_expected_{expected_status}",
                        batch_id,
                        order_index,
                    ),
                )

                if not cursor.fetchone():
                    raise ValueError(
                        f"Lagu lama tidak ditemukan pada batch {batch_id}, "
                        f"order_index {order_index}. Replacement dibatalkan."
                    )

                cursor.execute(
                    """
                    UPDATE song_export_batch_items
                    SET song_id = %s
                    WHERE batch_id = %s
                      AND order_index = %s
                    """,
                    (song["id"], batch_id, order_index),
                )

                if cursor.rowcount != 1:
                    raise ValueError(
                        f"Gagal mengganti lagu pada batch {batch_id}, "
                        f"order_index {order_index}."
                    )

            save_song_usage_with_connection(
                cursor,
                [song for _, song in replacements],
                mode,
                day,
            )

            conn.commit()
            return refill_run_id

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
