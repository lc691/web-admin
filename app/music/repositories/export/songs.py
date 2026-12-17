"""
Export Songs Repository
=======================

Repository khusus query lagu untuk proses export.

Business rules tidak ditulis di repository.
Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from typing import Any

from app.core.database import get_dict_cursor

from .types import (
    ExportMode,
    SongRow,
)


# ==========================================================
# AVAILABLE SONGS
# ==========================================================


def get_available_songs(
    *,
    mode: ExportMode,
    day: int,
    include_channel_ids: list[int] | None = None,
    exclude_channel_ids: list[int] | None = None,
    exclude_song_ids: list[int] | None = None,
) -> list[SongRow]:
    """Ambil stok dengan prioritas cooldown.

    Lagu yang belum digunakan pada lima Day sebelum Day export menjadi
    prioritas pertama. Jika belum cukup, lagu yang masih cooldown tetap
    tersedia sebagai fallback, diurutkan dari penggunaan paling lama.

    Riwayat berlaku global lintas mode dan channel.

    exclude_song_ids digunakan untuk mengecualikan lagu yang sudah
    menjadi anggota batch aktif agar tidak terpilih kembali sebagai
    kandidat replacement.
    """
    status_mapping = {
        "normal": "live",
        "clean": "live",
        "blacklist": "live",
        "topic": "topic",
        "no_ads": "no_ads",
    }

    status = status_mapping.get(mode)

    if status is None:
        raise ValueError(f"Mode export tidak dikenal: {mode}")

    # Urutan parameter mengikuti placeholder SQL.
    params: list[Any] = [day, day]

    conditions = ["s.status = %s"]
    params.append(status)

    if mode == "clean":
        conditions.append("cb.channel_id IS NULL")

    elif mode == "blacklist":
        conditions.append("cb.channel_id IS NOT NULL")

    if include_channel_ids:
        placeholders = ",".join(
            ["%s"] * len(include_channel_ids)
        )
        conditions.append(
            f"c.id IN ({placeholders})"
        )
        params.extend(include_channel_ids)

    if exclude_channel_ids:
        placeholders = ",".join(
            ["%s"] * len(exclude_channel_ids)
        )
        conditions.append(
            f"c.id NOT IN ({placeholders})"
        )
        params.extend(exclude_channel_ids)

    if exclude_song_ids:
        conditions.append(
            "NOT (s.id = ANY(%s))"
        )
        params.append(exclude_song_ids)

    sql = f"""
        SELECT
            s.id,
            s.title,
            s.youtube_url,
            a.name AS artist,
            c.id AS channel_id,
            c.name AS channel,
            usage.last_used_at,
            CASE
                WHEN NOT EXISTS (
                    SELECT 1
                    FROM song_usage recent
                    WHERE recent.song_id = s.id
                      AND recent.day BETWEEN %s - 5 AND %s - 1
                ) THEN 0
                ELSE 1
            END AS cooldown_priority
        FROM songs s
        JOIN artists a ON s.artist_id = a.id
        JOIN channels c ON a.channel_id = c.id
        LEFT JOIN channel_blacklists cb
            ON cb.channel_id = c.id
        LEFT JOIN LATERAL (
            SELECT MAX(su.used_at) AS last_used_at
            FROM song_usage su
            WHERE su.song_id = s.id
        ) usage ON TRUE
        WHERE {" AND ".join(conditions)}
        ORDER BY
            cooldown_priority ASC,
            usage.last_used_at ASC NULLS FIRST,
            RANDOM()
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(sql, params)
        return cursor.fetchall()

# ==========================================================
# EXPORTED SONGS
# ==========================================================


def get_exported_songs(
    batch_id: int,
) -> list[SongRow]:
    """
    Return exported songs from a batch.
    """

    with get_dict_cursor() as (cursor, _):
        cursor.execute(
            """
            SELECT
                s.id,
                s.title,
                s.status,
                s.youtube_url,
                a.name AS artist,
                c.id AS channel_id,
                c.name AS channel,
                bi.order_index
            FROM song_export_batch_items bi
            JOIN songs s
                ON bi.song_id = s.id
            JOIN artists a
                ON s.artist_id = a.id
            JOIN channels c
                ON a.channel_id = c.id
            WHERE bi.batch_id = %s
            ORDER BY bi.order_index
            """,
            (batch_id,),
        )

        return cursor.fetchall()
