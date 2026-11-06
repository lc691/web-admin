"""
Importer Update Repository
==========================
"""

from __future__ import annotations

from collections.abc import Sequence
from psycopg2.extras import DictCursor, execute_values

from .types import ImportItem


QUERY = """
UPDATE songs AS s
SET
    artist_id = source.artist_id,
    title = source.title,
    status = source.status,
    release_date = source.release_date,
    youtube_url = COALESCE(source.youtube_url, s.youtube_url),
    updated_at = NOW()
FROM (
    VALUES %s
) AS source (
    id,
    artist_id,
    title,
    status,
    release_date,
    youtube_url
)
WHERE s.id = source.id
"""


def bulk_update(cursor: DictCursor, items: Sequence[ImportItem]) -> int:
    if not items:
        return 0

    values = []
    for item in items:
        if item.song_id is None:
            raise ValueError("ImportItem.song_id is required for bulk update.")
        values.append((
            item.song_id,
            item.artist_id,
            item.title,
            item.status,
            item.release_date,
            item.youtube_url,
        ))

    execute_values(cursor, QUERY, values, page_size=500)
    return cursor.rowcount
