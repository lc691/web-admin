# app/music/repositories/import/update.py

from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import DictCursor, execute_values

from .types import ImportItem


def bulk_update(
    cursor: DictCursor,
    items: Sequence[ImportItem],
) -> int:
    """
    Bulk update songs.

    Returns
    -------
    int
        Total updated rows.
    """
    if not items:
        return 0

    query = """
        UPDATE songs AS s
        SET
            artist_id = v.artist_id,
            title = v.title,
            status = v.status,
            release_date = v.release_date
        FROM (
            VALUES %s
        ) AS v (
            id,
            artist_id,
            title,
            status,
            release_date
        )
        WHERE s.id = v.id
    """

    values = [
        (
            item.song_id,
            item.artist_id,
            item.title,
            item.status,
            item.release_date,
        )
        for item in items
    ]

    execute_values(
        cursor,
        query,
        values,
        page_size=500,
    )

    return cursor.rowcount
