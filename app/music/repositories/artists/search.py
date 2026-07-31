"""
Artists Search Repository - Complete Implementation
===================================================

Repository untuk pencarian dan DataTables Artists dengan integrasi:
- Channels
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
    ArtistFilters,
    ArtistListResult,
    DataTableResponse,
)


class ArtistSearchRepository:
    """
    Repository class untuk pencarian pada tabel artists.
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
        filters: ArtistFilters,
    ) -> Tuple[str, List[Any]]:
        """
        Build WHERE clause from filters.
        
        Args:
            filters: ArtistFilters dictionary
            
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
                    a.name ILIKE %s
                    OR c.name ILIKE %s
                )
            """)
            params.extend([keyword_like, keyword_like])

        # Channel filter
        if filters.get("channel_id") is not None:
            where.append("a.channel_id = %s")
            params.append(filters["channel_id"])

        # Has songs filter
        if filters.get("has_songs") is True:
            where.append("EXISTS (SELECT 1 FROM songs s WHERE s.artist_id = a.id)")
        elif filters.get("has_songs") is False:
            where.append("NOT EXISTS (SELECT 1 FROM songs s WHERE s.artist_id = a.id)")

        # Status filter (artist has songs with specific status)
        if filters.get("status") is not None:
            where.append("""
                EXISTS (
                    SELECT 1 FROM songs s
                    WHERE s.artist_id = a.id AND s.status = %s
                )
            """)
            params.append(filters["status"])

        # Date range
        if filters.get("date_from") is not None:
            where.append("a.created_at >= %s")
            params.append(filters["date_from"])

        if filters.get("date_to") is not None:
            where.append("a.created_at <= %s")
            params.append(filters["date_to"])

        # Exclude IDs
        if filters.get("exclude_ids"):
            placeholders = ",".join(["%s"] * len(filters["exclude_ids"]))
            where.append(f"a.id NOT IN ({placeholders})")
            params.extend(filters["exclude_ids"])

        if not where:
            return "", params

        return "WHERE " + " AND ".join(where), params

    # ==========================================================
    # BUILD HAVING CLAUSE
    # ==========================================================

    def build_having_clause(
        self,
        filters: ArtistFilters,
    ) -> Tuple[str, List[Any]]:
        """
        Build HAVING clause for aggregations.
        
        Args:
            filters: ArtistFilters dictionary
            
        Returns:
            Tuple of (having_sql, params)
        """
        having: List[str] = []
        params: List[Any] = []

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
    # SEARCH ARTISTS
    # ==========================================================

    def search_artists(
        self,
        filters: Optional[ArtistFilters] = None,
        start: int = 0,
        length: int = 20,
        order_by: str = "a.name",
        descending: bool = False,
        include_stats: bool = True,
        cursor=None,
    ) -> ArtistListResult:
        """
        Search artists with filters and pagination.
        
        Args:
            filters: ArtistFilters dictionary
            start: Pagination offset
            length: Pagination limit
            order_by: Sort column
            descending: Sort direction
            include_stats: Include song statistics
            cursor: Database cursor (optional)
            
        Returns:
            ArtistListResult with total, filtered, and artists
        """
        cursor = cursor or self.cursor
        filters = filters or {}
        
        try:
            if cursor:
                return self._search_artists_cursor(
                    filters, start, length, order_by, descending, include_stats, cursor
                )
            else:
                with self._get_cursor() as (c, _):
                    return self._search_artists_cursor(
                        filters, start, length, order_by, descending, include_stats, c
                    )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error searching artists: {e}")
            raise

    def _search_artists_cursor(
        self,
        filters: ArtistFilters,
        start: int,
        length: int,
        order_by: str,
        descending: bool,
        include_stats: bool,
        cursor,
    ) -> ArtistListResult:
        """Internal method to search artists with cursor."""
        where_sql, where_params = self.build_where_clause(filters)
        having_sql, having_params = self.build_having_clause(filters)
        
        direction = "DESC" if descending else "ASC"

        # Build SELECT fields
        select_fields = """
            a.id,
            a.channel_id,
            c.name AS channel_name,
            c.vermuk AS channel_vermuk,
            a.name,
            a.created_at,
            a.updated_at
        """
        
        if include_stats:
            select_fields += """
                ,
                COUNT(DISTINCT s.id) AS song_count,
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
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY a.id, a.channel_id, c.name, c.vermuk, a.name, a.created_at, a.updated_at
            {having_sql}
            ORDER BY {order_by} {direction}
            LIMIT %s OFFSET %s
        """

        all_params = where_params + having_params + [length, start]

        cursor.execute(sql, all_params)
        artists = [dict(row) for row in cursor.fetchall()]

        # Get counts
        total = self.count_total(cursor=cursor)
        filtered = self.count_filtered(filters, cursor=cursor)

        return {
            "total": total,
            "filtered": filtered,
            "artists": artists,
        }

    def search_artists_by_channel(
        self,
        channel_id: int,
        start: int = 0,
        length: int = 20,
        search: Optional[str] = None,
        cursor=None,
    ) -> ArtistListResult:
        """
        Search artists by channel.
        
        Args:
            channel_id: Channel ID
            start: Pagination offset
            length: Pagination limit
            search: Search keyword
            cursor: Database cursor (optional)
            
        Returns:
            ArtistListResult
        """
        filters = ArtistFilters(channel_id=channel_id, keyword=search)
        return self.search_artists(
            filters=filters,
            start=start,
            length=length,
            cursor=cursor,
        )

    def search_artists_by_keyword(
        self,
        keyword: str,
        start: int = 0,
        length: int = 20,
        channel_id: Optional[int] = None,
        cursor=None,
    ) -> ArtistListResult:
        """
        Search artists by keyword.
        
        Args:
            keyword: Search keyword
            start: Pagination offset
            length: Pagination limit
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            ArtistListResult
        """
        filters = ArtistFilters(keyword=keyword, channel_id=channel_id)
        return self.search_artists(
            filters=filters,
            start=start,
            length=length,
            cursor=cursor,
        )

    def search_artists_with_songs(
        self,
        start: int = 0,
        length: int = 20,
        channel_id: Optional[int] = None,
        min_songs: int = 1,
        cursor=None,
    ) -> ArtistListResult:
        """
        Search artists that have songs.
        
        Args:
            start: Pagination offset
            length: Pagination limit
            channel_id: Optional channel filter
            min_songs: Minimum songs
            cursor: Database cursor (optional)
            
        Returns:
            ArtistListResult
        """
        filters = ArtistFilters(
            channel_id=channel_id,
            has_songs=True,
            min_songs=min_songs,
        )
        return self.search_artists(
            filters=filters,
            start=start,
            length=length,
            order_by="song_count",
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
        channel_id: Optional[int] = None,
        cursor=None,
    ) -> List[Dict[str, Any]]:
        """
        Simple search by keyword.
        
        Args:
            keyword: Search keyword
            limit: Max results
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            List of artists
        """
        cursor = cursor or self.cursor
        filters = ArtistFilters(keyword=keyword, channel_id=channel_id)
        
        where_sql, params = self.build_where_clause(filters)
        
        sql = f"""
            SELECT
                a.id,
                a.name,
                a.channel_id,
                c.name AS channel_name,
                COUNT(DISTINCT s.id) AS song_count
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY a.id, a.name, a.channel_id, c.name
            ORDER BY a.name ASC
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
        channel_id: Optional[int] = None,
        cursor=None,
    ) -> List[Dict[str, Any]]:
        """
        Search artists by name.
        
        Args:
            name: Artist name
            limit: Max results
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            List of artists
        """
        cursor = cursor or self.cursor
        filters = ArtistFilters(keyword=name, channel_id=channel_id)
        
        where_sql, params = self.build_where_clause(filters)
        
        sql = f"""
            SELECT
                a.id,
                a.name,
                a.channel_id,
                c.name AS channel_name,
                COUNT(DISTINCT s.id) AS song_count
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY a.id, a.name, a.channel_id, c.name
            ORDER BY a.name ASC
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

    # ==========================================================
    # DATATABLE
    # ==========================================================

    def datatable(
        self,
        draw: int = 0,
        start: int = 0,
        length: int = 10,
        search: str = "",
        channel_id: Optional[int] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        order_column: int = 0,
        order_dir: str = "desc",
        cursor=None,
    ) -> DataTableResponse:
        """
        DataTable endpoint for artists.
        
        Args:
            draw: DataTable draw counter
            start: Pagination offset
            length: Pagination limit
            search: Search keyword
            channel_id: Channel filter
            has_songs: Filter by songs existence
            status: Filter by song status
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
            0: "a.id",
            1: "a.name",
            2: "c.name",
            3: "song_count",
            4: "uploaded_songs",
            5: "pending_songs",
            6: "a.created_at",
            7: "a.updated_at",
        }
        order_by = columns.get(order_column, "a.name")
        descending = order_dir.lower() == "desc"

        # Build filters
        filters = ArtistFilters(
            keyword=search,
            channel_id=channel_id,
            has_songs=has_songs,
            status=status,
            min_songs=min_songs,
            max_songs=max_songs,
        )

        # Search
        result = self.search_artists(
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
            "data": result["artists"],
        }

    # ==========================================================
    # COUNT FUNCTIONS
    # ==========================================================

    def count_total(self, cursor=None) -> int:
        """
        Count all artists.
        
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
            logger.error(f"Error counting total artists: {e}")
            raise

    def _count_total_cursor(self, cursor) -> int:
        """Internal method to count total artists with cursor."""
        cursor.execute("SELECT COUNT(*) AS total FROM artists")
        return cursor.fetchone()["total"]

    def count_filtered(self, filters: ArtistFilters, cursor=None) -> int:
        """
        Count filtered artists.
        
        Args:
            filters: ArtistFilters dictionary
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
                SELECT a.id
                FROM artists a
                INNER JOIN channels c ON c.id = a.channel_id
                LEFT JOIN songs s ON s.artist_id = a.id
                {where_sql}
                GROUP BY a.id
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
            logger.error(f"Error counting filtered artists: {e}")
            raise

    def _count_filtered_cursor(
        self,
        sql: str,
        where_params: List[Any],
        having_params: List[Any],
        cursor,
    ) -> int:
        """Internal method to count filtered artists with cursor."""
        cursor.execute(sql, where_params + having_params)
        return cursor.fetchone()["total"]

    def count_by_channel(self, channel_id: int, cursor=None) -> int:
        """
        Count artists by channel.
        
        Args:
            channel_id: Channel ID
            cursor: Database cursor (optional)
            
        Returns:
            Total count
        """
        filters = ArtistFilters(channel_id=channel_id)
        return self.count_filtered(filters, cursor=cursor)

    def count_with_songs(self, channel_id: Optional[int] = None, cursor=None) -> int:
        """
        Count artists that have songs.
        
        Args:
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            Total count
        """
        filters = ArtistFilters(has_songs=True, channel_id=channel_id)
        return self.count_filtered(filters, cursor=cursor)

    def count_without_songs(self, channel_id: Optional[int] = None, cursor=None) -> int:
        """
        Count artists that have no songs.
        
        Args:
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            Total count
        """
        filters = ArtistFilters(has_songs=False, channel_id=channel_id)
        return self.count_filtered(filters, cursor=cursor)

    # ==========================================================
    # AUTOCOMPLETE / SUGGEST
    # ==========================================================

    def suggest_artists(
        self,
        keyword: str,
        limit: int = 10,
        channel_id: Optional[int] = None,
        cursor=None,
    ) -> List[Dict[str, Any]]:
        """
        Autocomplete suggestions for artists.
        
        Args:
            keyword: Search keyword
            limit: Max results
            channel_id: Optional channel filter
            cursor: Database cursor (optional)
            
        Returns:
            List of artist suggestions
        """
        cursor = cursor or self.cursor
        filters = ArtistFilters(keyword=keyword, channel_id=channel_id)
        
        where_sql, params = self.build_where_clause(filters)
        
        sql = f"""
            SELECT
                a.id,
                a.name,
                a.channel_id,
                c.name AS channel_name,
                COUNT(DISTINCT s.id) AS song_count
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY a.id, a.name, a.channel_id, c.name
            ORDER BY a.name ASC
            LIMIT %s
        """

        try:
            if cursor:
                return self._suggest_artists_cursor(sql, params, limit, cursor)
            else:
                with self._get_cursor() as (c, _):
                    return self._suggest_artists_cursor(sql, params, limit, c)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error suggesting artists: {e}")
            raise

    def _suggest_artists_cursor(
        self,
        sql: str,
        params: List[Any],
        limit: int,
        cursor,
    ) -> List[Dict[str, Any]]:
        """Internal method to suggest artists with cursor."""
        cursor.execute(sql, params + [limit])
        return [dict(row) for row in cursor.fetchall()]

    # ==========================================================
    # ADVANCED SEARCH
    # ==========================================================

    def advanced_search(
        self,
        name: Optional[str] = None,
        channel_name: Optional[str] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        start: int = 0,
        length: int = 20,
        cursor=None,
    ) -> ArtistListResult:
        """
        Advanced search with multiple fields.
        
        Args:
            name: Artist name filter
            channel_name: Channel name filter
            has_songs: Filter by songs existence
            status: Filter by song status
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Created date from
            date_to: Created date to
            start: Pagination offset
            length: Pagination limit
            cursor: Database cursor (optional)
            
        Returns:
            ArtistListResult
        """
        cursor = cursor or self.cursor
        
        where = []
        params = []

        if name:
            where.append("a.name ILIKE %s")
            params.append(f"%{name.strip()}%")

        if channel_name:
            where.append("c.name ILIKE %s")
            params.append(f"%{channel_name.strip()}%")

        if has_songs is True:
            where.append("EXISTS (SELECT 1 FROM songs s WHERE s.artist_id = a.id)")
        elif has_songs is False:
            where.append("NOT EXISTS (SELECT 1 FROM songs s WHERE s.artist_id = a.id)")

        if status:
            where.append("""
                EXISTS (
                    SELECT 1 FROM songs s
                    WHERE s.artist_id = a.id AND s.status = %s
                )
            """)
            params.append(status)

        if date_from:
            where.append("a.created_at >= %s")
            params.append(date_from)

        if date_to:
            where.append("a.created_at <= %s")
            params.append(date_to)

        where_sql = "WHERE " + " AND ".join(where) if where else ""

        having = []
        if min_songs is not None:
            having.append("COUNT(DISTINCT s.id) >= %s")
            params.append(min_songs)

        if max_songs is not None:
            having.append("COUNT(DISTINCT s.id) <= %s")
            params.append(max_songs)

        having_sql = "HAVING " + " AND ".join(having) if having else ""

        sql = f"""
            SELECT
                a.id,
                a.name,
                a.channel_id,
                c.name AS channel_name,
                c.vermuk AS channel_vermuk,
                COUNT(DISTINCT s.id) AS song_count,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN ('released', 'topic', 'live', 'no_ads')
                ) AS uploaded_songs,
                COUNT(DISTINCT s.id) FILTER (
                    WHERE s.status IN ('draft', 'review', 'approved', 'scheduled', 'unreleased')
                ) AS pending_songs,
                MIN(s.created_at) AS first_song,
                MAX(s.created_at) AS last_song,
                a.created_at,
                a.updated_at
            FROM artists a
            INNER JOIN channels c ON c.id = a.channel_id
            LEFT JOIN songs s ON s.artist_id = a.id
            {where_sql}
            GROUP BY a.id, a.name, a.channel_id, c.name, c.vermuk, a.created_at, a.updated_at
            {having_sql}
            ORDER BY a.name ASC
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
    ) -> ArtistListResult:
        """Internal method for advanced search with cursor."""
        cursor.execute(sql, params + [length, start])
        artists = [dict(row) for row in cursor.fetchall()]

        return {
            "total": self.count_total(cursor=cursor),
            "filtered": len(artists),
            "artists": artists,
        }


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    'ArtistSearchRepository',
]