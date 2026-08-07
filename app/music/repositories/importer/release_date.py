from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import (
    DictCursor,
    execute_values,
)

from .types import ReleaseDateItem


def bulk_update_release_date(
    cursor: DictCursor,
    items: Sequence[ReleaseDateItem],
) -> int:
    """
    Bulk update song release dates.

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
            release_date = v.release_date,
            updated_at = NOW()
        FROM (
            VALUES %s
        ) AS v (
            id,
            release_date
        )
        WHERE s.id = v.id
    """

    values = [
        (
            item.song_id,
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
