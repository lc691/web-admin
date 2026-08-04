# app/music/repositories/import/insert.py

from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import DictCursor, execute_values

from .types import ImportItem


def bulk_insert(
    cursor: DictCursor,
    items: Sequence[ImportItem],
) -> int:
    """
    Bulk insert songs.

    Returns
    -------
    int
        Total inserted rows.
    """
    if not items:
        return 0

    execute_values(
        cursor,
        """
        INSERT INTO songs (
            artist_id,
            title,
            status,
            release_date
        )
        VALUES %s
        """,
        [
            (
                item.artist_id,
                item.title,
                item.status,
                item.release_date,
            )
            for item in items
        ],
        page_size=500,
    )

    return len(items)
