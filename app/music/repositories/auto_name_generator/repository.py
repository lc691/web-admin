from __future__ import annotations

from typing import Any


class AutoNameGeneratorRepository:
    """Read-only repository for global duplicate checks."""

    @staticmethod
    def _values(cursor: Any, sql: str) -> set[str]:
        cursor.execute(sql)
        rows = cursor.fetchall() or []
        values: set[str] = set()
        for row in rows:
            if isinstance(row, dict):
                value = next(iter(row.values()), None)
            else:
                value = row[0] if row else None
            if value:
                values.add(str(value))
        return values

    @classmethod
    def existing_titles(cls, cursor: Any) -> set[str]:
        return cls._values(
            cursor,
            """
            SELECT lower(regexp_replace(trim(title), '\\s+', ' ', 'g')) AS value
            FROM public.songs
            WHERE title IS NOT NULL AND trim(title) <> ''
            """,
        )

    @classmethod
    def existing_artists(cls, cursor: Any) -> set[str]:
        return cls._values(
            cursor,
            """
            SELECT lower(regexp_replace(trim(name), '\\s+', ' ', 'g')) AS value
            FROM public.artists
            WHERE name IS NOT NULL AND trim(name) <> ''
            """,
        )
