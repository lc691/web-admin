"""
Songs Filters Repository
========================

Helper untuk membuat filter query songs.
"""

from __future__ import annotations

from typing import Any

from .types import SongFilters


class SongFilterRepository:
    """
    Repository helper untuk WHERE clause.
    """

    @staticmethod
    def build(
        filters: SongFilters,
    ) -> tuple[str, list[Any]]:
        where: list[str] = []
        params: list[Any] = []

        keyword = filters.get("keyword")

        if keyword:
            like = f"%{keyword}%"

            where.append(
                """
                (
                    s.title ILIKE %s
                    OR a.name ILIKE %s
                    OR c.name ILIKE %s
                )
                """
            )

            params.extend(
                (
                    like,
                    like,
                    like,
                )
            )

        channel_id = filters.get("channel_id")

        if channel_id is not None:
            where.append(
                "c.id = %s"
            )

            params.append(
                channel_id,
            )

        artist_id = filters.get("artist_id")

        if artist_id is not None:
            where.append(
                "a.id = %s"
            )

            params.append(
                artist_id,
            )

        status = filters.get("status")

        if status is not None:
            where.append(
                "s.status = %s"
            )

            params.append(
                status,
            )

        release_date = filters.get("release_date")

        if release_date is not None:
            where.append(
                "s.release_date = %s"
            )

            params.append(
                release_date,
            )

        if not where:
            return "", params

        return (
            "WHERE " + " AND ".join(where),
            params,
        )
