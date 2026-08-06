"""
Artist Filter Repository
========================

SQL filter builder untuk feature Artists.
"""

from __future__ import annotations

from .types import ArtistFilters


class ArtistFilterRepository:
    """
    SQL filter builder.
    """

    # ==========================================================
    # SORTABLE COLUMNS
    # ==========================================================

    SORTABLE_COLUMNS = {
        0: "a.id",
        1: "a.name",
        2: "c.name",
        3: "song_count",
        4: "uploaded_songs",
        5: "pending_songs",
        6: "a.created_at",
        7: "a.updated_at",
    }

    # ==========================================================
    # BUILD WHERE
    # ==========================================================

    @staticmethod
    def build_where_clause(
        filters: ArtistFilters,
    ) -> tuple[str, list]:
        """
        Build WHERE clause.
        """

        where: list[str] = []
        params: list = []

        keyword = filters.get("keyword")

        if keyword:

            keyword = f"%{keyword.strip()}%"

            where.append(
                """
                (
                    a.name ILIKE %s
                    OR c.name ILIKE %s
                )
                """
            )

            params.extend(
                [
                    keyword,
                    keyword,
                ]
            )

        channel_id = filters.get("channel_id")

        if channel_id is not None:

            where.append(
                "a.channel_id = %s"
            )

            params.append(
                channel_id,
            )

        if filters.get("has_songs") is True:

            where.append(
                """
                EXISTS
                (
                    SELECT 1
                    FROM songs s
                    WHERE s.artist_id = a.id
                )
                """
            )

        elif filters.get("has_songs") is False:

            where.append(
                """
                NOT EXISTS
                (
                    SELECT 1
                    FROM songs s
                    WHERE s.artist_id = a.id
                )
                """
            )

        status = filters.get("status")

        if status:

            where.append(
                """
                EXISTS
                (
                    SELECT 1
                    FROM songs s
                    WHERE
                        s.artist_id = a.id
                        AND s.status = %s
                )
                """
            )

            params.append(
                status,
            )

        if not where:

            return "", params

        return (
            "WHERE " + " AND ".join(where),
            params,
        )

    # ==========================================================
    # BUILD HAVING
    # ==========================================================

    @staticmethod
    def build_having_clause(
        filters: ArtistFilters,
    ) -> tuple[str, list]:
        """
        Build HAVING clause.
        """

        having: list[str] = []
        params: list = []

        if filters.get("min_songs") is not None:

            having.append(
                "COUNT(DISTINCT s.id) >= %s"
            )

            params.append(
                filters["min_songs"],
            )

        if filters.get("max_songs") is not None:

            having.append(
                "COUNT(DISTINCT s.id) <= %s"
            )

            params.append(
                filters["max_songs"],
            )

        if not having:

            return "", params

        return (
            "HAVING " + " AND ".join(having),
            params,
        )

    # ==========================================================
    # ORDER COLUMN
    # ==========================================================

    @classmethod
    def order_by(
        cls,
        column: int,
        direction: str,
    ) -> tuple[str, bool]:
        """
        Resolve ORDER BY column.
        """

        return (
            cls.SORTABLE_COLUMNS.get(
                column,
                "a.id",
            ),
            direction.lower() == "desc",
        )


    @staticmethod
    def build(
        filters: ArtistFilters,
    ) -> tuple[str, list]:
        """
        Build WHERE clause.
        """

        where: list[str] = []
        params: list = []

        keyword = filters.get("keyword")

        if keyword:

            where.append(
                """
                (
                    a.name ILIKE %s
                    OR c.name ILIKE %s
                )
                """
            )

            keyword = f"%{keyword.strip()}%"

            params.extend(
                [
                    keyword,
                    keyword,
                ],
            )

        channel_id = filters.get("channel_id")

        if channel_id:

            where.append(
                "a.channel_id = %s",
            )

            params.append(
                channel_id,
            )

        if not where:

            return "", params

        return (
            "WHERE " + " AND ".join(where),
            params,
        )
