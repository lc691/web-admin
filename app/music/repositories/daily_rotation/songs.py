"""Query stok lagu Daily Rotation.
Hanya mengambil lagu yang memiliki link YouTube.
Tidak memfilter status lagu.
"""
from __future__ import annotations
from typing import Any


def get_rotation_songs(cursor) -> list[dict[str, Any]]:
    cursor.execute(
        """
        SELECT
            s.id,
            s.title,
            s.status::text AS status,
            s.youtube_url,
            s.artist_id,
            a.name AS artist,
            c.id AS channel_id,
            c.name AS channel
        FROM songs AS s
        JOIN artists AS a ON a.id = s.artist_id
        JOIN channels AS c ON c.id = a.channel_id
        WHERE
            s.youtube_url IS NOT NULL
            AND BTRIM(s.youtube_url) <> ''
        ORDER BY c.id ASC, s.id ASC
        """
    )

    return [dict(row) for row in cursor.fetchall()]
