"""
Importer Insert Repository
==========================

Bulk insert songs menggunakan PostgreSQL
execute_values().
"""

from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import (
    DictCursor,
    execute_values,
)

from .types import ImportItem


QUERY = """
INSERT INTO songs (
    artist_id,
    title,
    status,
    release_date,
    youtube_url
)
VALUES %s
"""


def bulk_insert(
    cursor: DictCursor,
    items: Sequence[ImportItem],
) -> int:
    """
    Bulk insert songs.

    URL YouTube kosong disimpan sebagai NULL.

    Returns
    -------
    int
        Number of inserted rows.
    """

    if not items:
        return 0

    values: list[tuple] = [
        (
            item.artist_id,
            item.title,
            item.status,
            item.release_date,
            item.youtube_url,
        )
        for item in items
    ]

    execute_values(
        cursor,
        QUERY,
        values,
        page_size=500,
    )

    return cursor.rowcount
