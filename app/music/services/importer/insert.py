"""
Importer Insert Repository
==========================
"""

from __future__ import annotations

from collections.abc import Sequence
from psycopg2.extras import DictCursor, execute_values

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


def bulk_insert(cursor: DictCursor, items: Sequence[ImportItem]) -> int:
    if not items:
        return 0

    values = [
        (
            item.artist_id,
            item.title,
            item.status,
            item.release_date,
            item.youtube_url,
        )
        for item in items
    ]

    execute_values(cursor, QUERY, values, page_size=500)
    return cursor.rowcount
