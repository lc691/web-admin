"""
Channels Search Repository - Complete Implementation
=====================================================

Repository untuk pencarian dan DataTables Channels dengan integrasi:
- Artists
- Songs
- Advanced filtering
- Sorting
- Pagination
- Full-text search

Repository hanya bertanggung jawab menjalankan query PostgreSQL.
"""

from __future__ import annotations

from typing import Any, List, Optional, Dict, Tuple
from datetime import datetime

from app.core.database import get_dict_cursor

from .types import (
    ChannelFilters,
    ChannelListResult,
    DataTableResponse,
)


class ChannelSearchRepository:
    """
    Repository class untuk pencarian pada tabel channels.
    """

    def __init__(self, cursor=None):
        """
        Initialize repository with optional database cursor.

        Args:
            cursor: Optional database cursor. If not provided, will create new connections.
        """
        self.cursor = cursor

    def _get_cursor(self):
        """
        Get cursor context manager.

        Returns:
            Cursor context manager
        """
        if self.cursor:
            return self.cursor
        else:
            return get_dict_cursor()

    # ==========================================================
    # BUILD WHERE CLAUSE
    # ==========================================================

    def build_where_clause(
        self,
        filters: ChannelFilters,
    ) -> Tuple[str, List[Any]]:
        """
        Build WHERE clause from filters.

        Args:
            filters: ChannelFilters dictionary

        Returns:
            Tuple of (where_sql, params)
        """
        where: List[str] = []
        params: List[Any] = []

        # Keyword search
        keyword = filters.get("keyword")
        if keyword:
            keyword_like = f"%{keyword.strip()}%"
            where.append("""
                (
                    c.name ILIKE %s
                    OR c.email ILIKE %s
                    OR c.notes ILIKE %s
                )
            """)
            params.extend([keyword_like, keyword_like, keyword_like])

        # Vermuk filter
        if filters.get("vermuk") is not None:
            where.append("c.vermuk = %s")
            params.append(filters["vermuk"])

        # Label filter (independent from vermuk; both may be true)
        if filters.get("label") is not None:
            where.append("c.label = %s")
            params.append(filters["label"])

        # Email filter
        if filters.get("email"):
            where.append("c.email = %s")
            params.append(filters["email"])

        # Has artists filter
        if filters.get("has_artists") is True:
            where.append("EXISTS (SELECT 1 FROM artists a WHERE a.channel_id = c.id)")
        elif filters.get("has_artists") is False:
            where.append("NOT EXISTS (SELECT 1 FROM artists a WHERE a.channel_id = c.id)")

        # Has songs filter
        if filters.get("has_songs") is True:
            where.append("""
                EXISTS (
                    SELECT 1 FROM artists a
                    JOIN songs s ON s.artist_id = a.id
                    WHERE a.channel_id = c.id
                )
            """)
        elif filters.get("has_songs") is False:
            where.append("""
                NOT EXISTS (
                    SELECT 1 FROM artists a
                    JOIN songs s ON s.artist_id = a.id
                    WHERE a.channel_id = c.id
                )
            """)

        # Date range
        if filters.get("date_from") is not None:
            where.append("c.created_at >= %s")
            params.append(filters["date_from"])

        if filters.get("date_to") is not None:
            where.append("c.created_at <= %s")
            params.append(filters["date_to"])

        # Exclude IDs
        if filters.get("exclude_ids"):
            placeholders = ",".join(["%s"] * len(filters["exclude_ids"]))
            where.append(f"c.id NOT IN ({placeholders})")
            params.extend(filters["exclude_ids"])

        if not where:
            return "", params

        return "WHERE " + " AND ".join(where), params

    # ==========================================================
    # BUILD HAVING CLAUSE
    # ==========================================================

    def build_having_clause(
        self,
        filters: ChannelFilters,
    ) -> Tuple[str, List[Any]]:
        """
        Build HAVING clause for aggregations.

        Args:
            filters: ChannelFilters dictionary

        Returns:
            Tuple of (having_sql, params)
        """
        having: List[str] = []
        params: List[Any] = []

        # Min artists
        if filters.get("min_artists") is not None:
            having.append("COUNT(DISTINCT a.id) >= %s")
            params.append(filters["min_artists"])

        # Max artists
        if filters.get("max_artists") is not None:
            having.append("COUNT(DISTINCT a.id) <= %s")
            params.append(filters["max_artists"])

        # Min songs
        if filters.get("min_songs") is not None:
            having.append("COUNT(DISTINCT s.id) >= %s")
            params.append(filters["min_songs"])

        # Max songs
        if filters.get("max_songs") is not None:
            having.append("COUNT(DISTINCT s.id) <= %s")
            params.append(filters["max_songs"])

        if not having:
            return "", params

        return "HAVING " + " AND ".join(having), params

    # ==========================================================
    # SEARCH CHANNELS
    # ==========================================================

    def search_channels(
        self,
        filters: Optional[ChannelFilters] = None,
        start: int = 0,
        length: int = 20,
        order_by: str = "c.name",
        descending: bool = False,
        include_stats: bool = True,
        cursor=None,
    ) -> ChannelListResult:
        """
        Search channels with filters and pagination.

        Args:
            filters: ChannelFilters dictionary
            start: Pagination offset
            length: Pagination limit
            order_by: Sort column
            descending: Sort direction
            include_stats: Include statistics
            cursor: Database cursor (optional)

        Returns:
            ChannelListResult with total, filtered, and channels
        """
        cursor = cursor or self.cursor
        filters = filters or {}

        try:
            if cursor:
                return self._search_channels_cursor(
                    filters, start, length, order_by, descending, include_stats, cursor
                )
            else:
                with self._get_cursor() as (c, _):
                    return self._search_channels_cursor(
                        filters, start, length, order_by, descending, include_stats, c
                    )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error searching channels: {e}")
            raise

    def _search_channels_cursor(
        self,
        filters: ChannelFilters,
        start: int,
        length: int,
        order_by: str,
        descending: bool,
        include_stats: bool,
        cursor,
    ) -> ChannelListResult:
        """Internal method to search channels with cursor."""
        where_sql, where_params = self.build_where_clause(filters)
        having_sql, having_params = self.build_having_clause(filters)

        direction = "DESC" if descending else "ASC"

        # Build SELECT fields
        select_fields = """
            c.id,
            c.name,
            c.email,
            c.vermuk,
            c.label,
            c.notes,
            c.created_at,
            c.updated_at
        """

        if include_stats:
            select_fields += """
                ,
                COUNT(DISTINCT a.id) AS total_artists,
                COUNT(DISTINCT s.id) AS total_songs,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN ('released', 'topic', 'live', 'no_ads')
                ) AS uploaded_songs,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN ('draft', 'review', 'approved', 'scheduled', 'unreleased')
                ) AS pending_songs,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status = 'take_down'
                ) AS takedown_songs,
                MIN(s.created_at) AS first_song_date,
                MAX(s.created_at) AS last_song_date
            """

        sql = f"""
            SELECT
                {select_fields}
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY c.id, c.name, c.email, c.vermuk, c.label, c.notes, c.created_at, c.updated_at
            {having_sql}
            ORDER BY {order_by} {direction}
            LIMIT %s OFFSET %s
        """

        all_params = where_params + having_params + [length, start]

        cursor.execute(sql, all_params)
        channels = [dict(row) for row in cursor.fetchall()]

        # Get counts
        total = self.count_total(cursor=cursor)
        filtered = self.count_filtered(filters, cursor=cursor)

        return {
            "total": total,
            "filtered": filtered,
            "channels": channels,
        }

    def search_channels_by_keyword(
        self,
        keyword: str,
        start: int = 0,
        length: int = 20,
        vermuk: Optional[bool] = None,
        cursor=None,
        label: Optional[bool] = None,
    ) -> ChannelListResult:
        """
        Search channels by keyword.

        Args:
            keyword: Search keyword
            start: Pagination offset
            length: Pagination limit
            vermuk: Optional vermuk filter
            cursor: Database cursor (optional)

        Returns:
            ChannelListResult
        """
        filters = ChannelFilters(keyword=keyword, vermuk=vermuk, label=label)
        return self.search_channels(
            filters=filters,
            start=start,
            length=length,
            cursor=cursor,
        )

    def search_channels_by_vermuk(
        self,
        vermuk: bool,
        start: int = 0,
        length: int = 20,
        cursor=None,
    ) -> ChannelListResult:
        """
        Search channels by vermuk status.

        Args:
            vermuk: Vermuk status
            start: Pagination offset
            length: Pagination limit
            cursor: Database cursor (optional)

        Returns:
            ChannelListResult
        """
        filters = ChannelFilters(vermuk=vermuk)
        return self.search_channels(
            filters=filters,
            start=start,
            length=length,
            cursor=cursor,
        )

    def search_channels_by_label(
        self,
        label: bool,
        start: int = 0,
        length: int = 20,
        cursor=None,
    ) -> ChannelListResult:
        """Search channels by label status."""
        filters = ChannelFilters(label=label)
        return self.search_channels(
            filters=filters,
            start=start,
            length=length,
            cursor=cursor,
        )

    def search_channels_with_songs(
        self,
        start: int = 0,
        length: int = 20,
        min_songs: int = 1,
        cursor=None,
    ) -> ChannelListResult:
        """
        Search channels that have songs.

        Args:
            start: Pagination offset
            length: Pagination limit
            min_songs: Minimum songs
            cursor: Database cursor (optional)

        Returns:
            ChannelListResult
        """
        filters = ChannelFilters(
            has_songs=True,
            min_songs=min_songs,
        )
        return self.search_channels(
            filters=filters,
            start=start,
            length=length,
            order_by="total_songs",
            descending=True,
            cursor=cursor,
        )

    # ==========================================================
    # SEARCH BY KEYWORD (Simple)
    # ==========================================================

    def search_by_keyword(
        self,
        keyword: str,
        limit: int = 20,
        vermuk: Optional[bool] = None,
        cursor=None,
        label: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """
        Simple search by keyword.

        Args:
            keyword: Search keyword
            limit: Max results
            vermuk: Optional vermuk filter
            cursor: Database cursor (optional)

        Returns:
            List of channels
        """
        cursor = cursor or self.cursor
        filters = ChannelFilters(keyword=keyword, vermuk=vermuk, label=label)

        where_sql, params = self.build_where_clause(filters)

        sql = f"""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.label,
                c.notes,
                c.created_at,
                c.updated_at,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY c.id, c.name, c.email, c.vermuk, c.label, c.notes, c.created_at, c.updated_at
            ORDER BY c.name ASC
            LIMIT %s
        """

        try:
            if cursor:
                return self._search_by_keyword_cursor(sql, params, limit, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._search_by_keyword_cursor(sql, params, limit, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error searching by keyword: {e}")
            raise

    def _search_by_keyword_cursor(
        self,
        sql: str,
        params: List[Any],
        limit: int,
        cursor,
    ) -> List[Dict[str, Any]]:
        """Internal method to search by keyword with cursor."""
        cursor.execute(sql, params + [limit])
        return [dict(row) for row in cursor.fetchall()]

    def search_by_name(
        self,
        name: str,
        limit: int = 20,
        cursor=None,
    ) -> List[Dict[str, Any]]:
        """
        Search channels by name.

        Args:
            name: Channel name
            limit: Max results
            cursor: Database cursor (optional)

        Returns:
            List of channels
        """
        cursor = cursor or self.cursor
        filters = ChannelFilters(keyword=name)

        where_sql, params = self.build_where_clause(filters)

        sql = f"""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.label,
                c.created_at,
                c.updated_at
            FROM channels c
            {where_sql}
            ORDER BY c.name ASC
            LIMIT %s
        """

        try:
            if cursor:
                return self._search_by_name_cursor(sql, params, limit, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._search_by_name_cursor(sql, params, limit, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error searching by name: {e}")
            raise

    def _search_by_name_cursor(
        self,
        sql: str,
        params: List[Any],
        limit: int,
        cursor,
    ) -> List[Dict[str, Any]]:
        """Internal method to search by name with cursor."""
        cursor.execute(sql, params + [limit])
        return [dict(row) for row in cursor.fetchall()]

    def search_by_email(
        self,
        email: str,
        cursor=None,
    ) -> Optional[Dict[str, Any]]:
        """
        Search channel by exact email.

        Args:
            email: Channel email
            cursor: Database cursor (optional)

        Returns:
            Channel dict or None
        """
        cursor = cursor or self.cursor

        try:
            if cursor:
                return self._search_by_email_cursor(email, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._search_by_email_cursor(email, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error searching by email: {e}")
            raise

    def _search_by_email_cursor(
        self,
        email: str,
        cursor,
    ) -> Optional[Dict[str, Any]]:
        """Internal method to search by email with cursor."""
        cursor.execute("""
            SELECT
                id,
                name,
                email,
                vermuk,
                label,
                notes,
                created_at,
                updated_at
            FROM channels
            WHERE email = %s
        """, (email,))

        row = cursor.fetchone()
        return dict(row) if row else None

    # ==========================================================
    # DATATABLE
    # ==========================================================

    def datatable(
        self,
        draw: int = 0,
        start: int = 0,
        length: int = 10,
        search: str = "",
        vermuk: Optional[bool] = None,
        email: Optional[str] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        order_column: int = 0,
        order_dir: str = "desc",
        cursor=None,
        label: Optional[bool] = None,
    ) -> DataTableResponse:
        """
        DataTable endpoint for channels.

        Args:
            draw: DataTable draw counter
            start: Pagination offset
            length: Pagination limit
            search: Search keyword
            vermuk: Vermuk filter
            email: Email filter
            has_artists: Has artists filter
            has_songs: Has songs filter
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs
            order_column: Sort column index
            order_dir: Sort direction
            cursor: Database cursor (optional)

        Returns:
            DataTableResponse
        """
        cursor = cursor or self.cursor

        # Map order column
        columns = {
            0: "c.id",
            1: "c.name",
            2: "c.email",
            3: "c.vermuk",
            4: "c.label",
            5: "total_artists",
            6: "total_songs",
            7: "uploaded_songs",
            8: "c.created_at",
            9: "c.updated_at",
        }
        order_by = columns.get(order_column, "c.name")
        descending = order_dir.lower() == "desc"

        # Build filters
        filters = ChannelFilters(
            keyword=search,
            vermuk=vermuk,
            label=label,
            email=email,
            has_artists=has_artists,
            has_songs=has_songs,
            min_artists=min_artists,
            max_artists=max_artists,
            min_songs=min_songs,
            max_songs=max_songs,
        )

        # Search
        result = self.search_channels(
            filters=filters,
            start=start,
            length=length,
            order_by=order_by,
            descending=descending,
            cursor=cursor,
        )

        return {
            "draw": draw,
            "recordsTotal": result["total"],
            "recordsFiltered": result["filtered"],
            "data": result["channels"],
        }

    # ==========================================================
    # COUNT FUNCTIONS
    # ==========================================================

    def count_total(self, cursor=None) -> int:
        """
        Count all channels.

        Args:
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        cursor = cursor or self.cursor

        try:
            if cursor:
                return self._count_total_cursor(cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._count_total_cursor(c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error counting total channels: {e}")
            raise

    def _count_total_cursor(self, cursor) -> int:
        """Internal method to count total channels with cursor."""
        cursor.execute("SELECT COUNT(*) AS total FROM channels")
        return cursor.fetchone()["total"]

    def count_filtered(self, filters: ChannelFilters, cursor=None) -> int:
        """
        Count filtered channels.

        Args:
            filters: ChannelFilters dictionary
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        cursor = cursor or self.cursor
        where_sql, where_params = self.build_where_clause(filters)
        having_sql, having_params = self.build_having_clause(filters)

        sql = f"""
            SELECT COUNT(*) AS total
            FROM (
                SELECT c.id
                FROM channels c
                LEFT JOIN artists a ON a.channel_id = c.id
                LEFT JOIN songs s ON s.artist_id = a.id
                {where_sql}
                GROUP BY c.id
                {having_sql}
            ) filtered
        """

        try:
            if cursor:
                return self._count_filtered_cursor(sql, where_params, having_params, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._count_filtered_cursor(sql, where_params, having_params, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error counting filtered channels: {e}")
            raise

    def _count_filtered_cursor(
        self,
        sql: str,
        where_params: List[Any],
        having_params: List[Any],
        cursor,
    ) -> int:
        """Internal method to count filtered channels with cursor."""
        cursor.execute(sql, where_params + having_params)
        return cursor.fetchone()["total"]

    def count_by_vermuk(self, vermuk: bool, cursor=None) -> int:
        """
        Count channels by vermuk status.

        Args:
            vermuk: Vermuk status
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        filters = ChannelFilters(vermuk=vermuk)
        return self.count_filtered(filters, cursor=cursor)

    def count_with_artists(self, cursor=None) -> int:
        """
        Count channels that have artists.

        Args:
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        filters = ChannelFilters(has_artists=True)
        return self.count_filtered(filters, cursor=cursor)

    def count_without_artists(self, cursor=None) -> int:
        """
        Count channels that have no artists.

        Args:
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        filters = ChannelFilters(has_artists=False)
        return self.count_filtered(filters, cursor=cursor)

    def count_with_songs(self, cursor=None) -> int:
        """
        Count channels that have songs.

        Args:
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        filters = ChannelFilters(has_songs=True)
        return self.count_filtered(filters, cursor=cursor)

    def count_without_songs(self, cursor=None) -> int:
        """
        Count channels that have no songs.

        Args:
            cursor: Database cursor (optional)

        Returns:
            Total count
        """
        filters = ChannelFilters(has_songs=False)
        return self.count_filtered(filters, cursor=cursor)

    # ==========================================================
    # AUTOCOMPLETE / SUGGEST
    # ==========================================================

    def suggest_channels(
        self,
        keyword: str,
        limit: int = 10,
        vermuk: Optional[bool] = None,
        cursor=None,
        label: Optional[bool] = None,
    ) -> List[Dict[str, Any]]:
        """
        Autocomplete suggestions for channels.

        Args:
            keyword: Search keyword
            limit: Max results
            vermuk: Optional vermuk filter
            cursor: Database cursor (optional)

        Returns:
            List of channel suggestions
        """
        cursor = cursor or self.cursor
        filters = ChannelFilters(keyword=keyword, vermuk=vermuk, label=label)

        where_sql, params = self.build_where_clause(filters)

        sql = f"""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.label,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY c.id, c.name, c.email, c.vermuk
            ORDER BY c.name ASC
            LIMIT %s
        """

        try:
            if cursor:
                return self._suggest_channels_cursor(sql, params, limit, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._suggest_channels_cursor(sql, params, limit, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error suggesting channels: {e}")
            raise

    def _suggest_channels_cursor(
        self,
        sql: str,
        params: List[Any],
        limit: int,
        cursor,
    ) -> List[Dict[str, Any]]:
        """Internal method to suggest channels with cursor."""
        cursor.execute(sql, params + [limit])
        return [dict(row) for row in cursor.fetchall()]

    # ==========================================================
    # ADVANCED SEARCH
    # ==========================================================

    def advanced_search(
        self,
        name: Optional[str] = None,
        email: Optional[str] = None,
        vermuk: Optional[bool] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        start: int = 0,
        length: int = 20,
        cursor=None,
        label: Optional[bool] = None,
    ) -> ChannelListResult:
        """
        Advanced search with multiple fields.

        Args:
            name: Channel name filter
            email: Channel email filter
            vermuk: Vermuk filter
            has_artists: Has artists filter
            has_songs: Has songs filter
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Created date from
            date_to: Created date to
            start: Pagination offset
            length: Pagination limit
            cursor: Database cursor (optional)

        Returns:
            ChannelListResult
        """
        cursor = cursor or self.cursor

        where = []
        params = []

        if name:
            where.append("c.name ILIKE %s")
            params.append(f"%{name.strip()}%")

        if email:
            where.append("c.email ILIKE %s")
            params.append(f"%{email.strip()}%")

        if vermuk is not None:
            where.append("c.vermuk = %s")
            params.append(vermuk)

        if label is not None:
            where.append("c.label = %s")
            params.append(label)

        if has_artists is True:
            where.append("EXISTS (SELECT 1 FROM artists a WHERE a.channel_id = c.id)")
        elif has_artists is False:
            where.append("NOT EXISTS (SELECT 1 FROM artists a WHERE a.channel_id = c.id)")

        if has_songs is True:
            where.append("""
                EXISTS (
                    SELECT 1 FROM artists a
                    JOIN songs s ON s.artist_id = a.id
                    WHERE a.channel_id = c.id
                )
            """)
        elif has_songs is False:
            where.append("""
                NOT EXISTS (
                    SELECT 1 FROM artists a
                    JOIN songs s ON s.artist_id = a.id
                    WHERE a.channel_id = c.id
                )
            """)

        if date_from:
            where.append("c.created_at >= %s")
            params.append(date_from)

        if date_to:
            where.append("c.created_at <= %s")
            params.append(date_to)

        where_sql = "WHERE " + " AND ".join(where) if where else ""

        having = []
        if min_artists is not None:
            having.append("COUNT(DISTINCT a.id) >= %s")
            params.append(min_artists)

        if max_artists is not None:
            having.append("COUNT(DISTINCT a.id) <= %s")
            params.append(max_artists)

        if min_songs is not None:
            having.append("COUNT(DISTINCT s.id) >= %s")
            params.append(min_songs)

        if max_songs is not None:
            having.append("COUNT(DISTINCT s.id) <= %s")
            params.append(max_songs)

        having_sql = "HAVING " + " AND ".join(having) if having else ""

        sql = f"""
            SELECT
                c.id,
                c.name,
                c.email,
                c.vermuk,
                c.label,
                c.notes,
                COUNT(DISTINCT a.id) AS artist_count,
                COUNT(DISTINCT s.id) AS song_count,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN ('released', 'topic', 'live', 'no_ads')
                ) AS uploaded_songs,
                c.created_at,
                c.updated_at
            FROM channels c
            LEFT JOIN artists a ON a.channel_id = c.id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY c.id, c.name, c.email, c.vermuk, c.label, c.notes, c.created_at, c.updated_at
            {having_sql}
            ORDER BY c.name ASC
            LIMIT %s OFFSET %s
        """

        try:
            if cursor:
                return self._advanced_search_cursor(sql, params, length, start, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._advanced_search_cursor(sql, params, length, start, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error in advanced search: {e}")
            raise

    def _advanced_search_cursor(
        self,
        sql: str,
        params: List[Any],
        length: int,
        start: int,
        cursor,
    ) -> ChannelListResult:
        """Internal method for advanced search with cursor."""
        cursor.execute(sql, params + [length, start])
        channels = [dict(row) for row in cursor.fetchall()]

        return {
            "total": self.count_total(cursor=cursor),
            "filtered": len(channels),
            "channels": channels,
        }


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    'ChannelSearchRepository',
]
