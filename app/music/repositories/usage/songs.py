"""
Usage Songs Repository
======================

Repository untuk daftar lagu aktif dan riwayat replacement per refill run.
"""

from __future__ import annotations

from app.core.database import get_dict_cursor

from .types import UsageSong


def get_usage_songs(*, batch_id: int) -> list[UsageSong]:
    """Return only the currently active songs in the batch.

    Replaced historical songs remain stored in the database but are not
    included in the Usage display. Export Replacement uses is_latest_refill.
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            WITH latest_run AS (
                SELECT id, run_number
                FROM song_export_refill_runs
                WHERE batch_id = %s
                ORDER BY run_number DESC, id DESC
                LIMIT 1
            )
            SELECT
                bi.song_id,
                s.title,
                s.youtube_url,
                a.name AS artist_name,
                c.name AS channel_name,
                s.status::text AS status,
                bi.order_index AS "order",
                CASE
                    WHEN current_replacement.id IS NOT NULL
                        THEN 'replacement'
                    ELSE 'original'
                END::text AS display_type,
                COALESCE(current_replacement.run_number, 0)::integer
                    AS refill_number,
                TRUE AS is_active,
                (
                    current_replacement.refill_run_id = lr.id
                    AND lr.id IS NOT NULL
                ) AS is_latest_refill,
                NULL::timestamp AS replaced_at,
                NULL::text AS replacement_reason
            FROM song_export_batch_items bi
            JOIN songs s ON s.id = bi.song_id
            JOIN artists a ON a.id = s.artist_id
            JOIN channels c ON c.id = a.channel_id
            LEFT JOIN LATERAL (
                SELECT
                    r.id,
                    r.refill_run_id,
                    rr.run_number
                FROM song_export_replacements r
                LEFT JOIN song_export_refill_runs rr
                    ON rr.id = r.refill_run_id
                WHERE r.batch_id = bi.batch_id
                  AND r.order_index = bi.order_index
                  AND r.new_song_id = bi.song_id
                ORDER BY r.replaced_at DESC, r.id DESC
                LIMIT 1
            ) current_replacement ON TRUE
            LEFT JOIN latest_run lr ON TRUE
            WHERE bi.batch_id = %s
            ORDER BY bi.order_index
            """,
            (batch_id, batch_id),
        )

        return [dict(row) for row in cursor.fetchall()]


def count_usage_songs(*, batch_id: int) -> int:
    """Return active songs in the batch (history rows are not counted)."""

    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            SELECT COUNT(*) AS total
            FROM song_export_batch_items
            WHERE batch_id = %s
            """,
            (batch_id,),
        )
        return cursor.fetchone()["total"]
