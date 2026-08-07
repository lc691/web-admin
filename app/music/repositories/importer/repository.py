from __future__ import annotations

from collections.abc import Sequence

from psycopg2.extras import DictCursor

from .insert import bulk_insert
from .release_date import bulk_update_release_date
from .types import (
    ImportItem,
    ReleaseDateItem,
)
from .update import bulk_update


class ImportRepository:
    """
    Repository facade untuk import songs.
    """

    bulk_insert = staticmethod(
        bulk_insert,
    )

    bulk_update = staticmethod(
        bulk_update,
    )

    bulk_update_release_date = staticmethod(
        bulk_update_release_date,
    )

    @classmethod
    def bulk_upsert(
        cls,
        cursor: DictCursor,
        insert_items: Sequence[ImportItem],
        update_items: Sequence[ImportItem],
    ) -> tuple[int, int]:
        """
        Bulk insert and update songs.

        Returns
        -------
        tuple[int, int]
            (inserted, updated)
        """

        inserted = cls.bulk_insert(
            cursor,
            insert_items,
        )

        updated = cls.bulk_update(
            cursor,
            update_items,
        )

        return (
            inserted,
            updated,
        )

    @classmethod
    def bulk_release_date(
        cls,
        cursor: DictCursor,
        items: Sequence[ReleaseDateItem],
    ) -> int:
        """
        Bulk update release date.

        Returns
        -------
        int
            Total updated rows.
        """

        return cls.bulk_update_release_date(
            cursor,
            items,
        )
