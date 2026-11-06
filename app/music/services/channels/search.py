"""
Channel Search Service - Complete Implementation

Business logic untuk search Channel dengan integrasi:
- Artists
- Songs
- DataTable support
- Autocomplete
- Advanced search
- Filter validation
"""

from typing import Optional, Dict, Any, List
import logging

from app.music.repositories.channels.search import ChannelSearchRepository

from .exceptions import (
    ChannelError,
    InvalidFilterError,
    InvalidSortError,
    InvalidPaginationError,
)
from .validator import ChannelValidator
from .mapper import ChannelMapper

logger = logging.getLogger(__name__)


class ChannelSearchService:
    """
    Service untuk search Channel.
    """

    # ==========================================================
    # MAIN SEARCH
    # ==========================================================

    @staticmethod
    def search_channels(
        cursor,
        keyword: Optional[str] = None,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
        email: Optional[str] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        start: int = 0,
        length: int = 20,
        order_by: str = "name",
        order_dir: str = "asc",
    ) -> Dict[str, Any]:
        """
        Search channels with filters.

        Args:
            cursor: Database cursor
            keyword: Search keyword
            vermuk: Filter by vermuk
            email: Filter by email
            has_artists: Has artists
            has_songs: Has songs
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs
            start: Pagination offset
            length: Pagination limit
            order_by: Sort column
            order_dir: Sort direction

        Returns:
            Search results with metadata
        """
        try:
            logger.debug(f"Searching channels with keyword: {keyword}")

            # Build filters
            filters = {}
            if keyword:
                filters['keyword'] = keyword
            if vermuk is not None:
                filters['vermuk'] = vermuk
            if label is not None:
                filters['label'] = label
            if email:
                filters['email'] = email
            if has_artists is not None:
                filters['has_artists'] = has_artists
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if min_artists is not None:
                filters['min_artists'] = min_artists
            if max_artists is not None:
                filters['max_artists'] = max_artists
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs

            # Validate filters
            validated_filters = ChannelValidator.validate_filter_params(filters)

            # Validate sort
            order_by, order_dir = ChannelValidator.validate_sort_params(
                order_by, order_dir
            )

            # Validate pagination
            start, length = ChannelValidator.validate_pagination_params(
                start, length, max_length=1000
            )

            # Search
            result = ChannelSearchRepository.search_channels(
                filters=validated_filters,
                start=start,
                length=length,
                order_by=order_by,
                descending=order_dir.lower() == "desc",
                include_stats=True,
            )

            # Format results
            channels = [
                ChannelMapper.from_db_to_dto(item)
                for item in result.get('channels', [])
            ]

            return ChannelMapper.to_response(
                data={
                    'channels': [c.to_dict() for c in channels],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                    'start': start,
                    'length': length,
                    'order_by': order_by,
                    'order_dir': order_dir,
                },
                status_code=200,
                message=f"Found {len(channels)} channels"
            )

        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error searching channels: {e}")
            raise ChannelError(f"Failed to search channels: {str(e)}")

    # ==========================================================
    # SIMPLE SEARCH
    # ==========================================================

    @staticmethod
    def search_by_keyword(
        cursor,
        keyword: str,
        limit: int = 20,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Simple search by keyword.

        Args:
            cursor: Database cursor
            keyword: Search keyword
            limit: Max results
            vermuk: Optional vermuk filter

        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching channels by keyword: {keyword}")

            results = ChannelSearchRepository.search_by_keyword(
                keyword=keyword,
                limit=limit,
                vermuk=vermuk,
                label=label,
            )

            return ChannelMapper.to_response(
                data=results,
                status_code=200,
                message=f"Found {len(results)} channels matching '{keyword}'"
            )

        except Exception as e:
            logger.error(f"Error searching by keyword: {e}")
            raise ChannelError(f"Failed to search by keyword: {str(e)}")

    @staticmethod
    def search_by_name(
        cursor,
        name: str,
        limit: int = 20,
    ) -> Dict[str, Any]:
        """
        Search channels by name.

        Args:
            cursor: Database cursor
            name: Channel name
            limit: Max results

        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching channels by name: {name}")

            results = ChannelSearchRepository.search_by_name(
                name=name,
                limit=limit,
            )

            return ChannelMapper.to_response(
                data=results,
                status_code=200,
                message=f"Found {len(results)} channels matching '{name}'"
            )

        except Exception as e:
            logger.error(f"Error searching by name: {e}")
            raise ChannelError(f"Failed to search by name: {str(e)}")

    @staticmethod
    def search_by_email(
        cursor,
        email: str,
    ) -> Dict[str, Any]:
        """
        Search channel by exact email.

        Args:
            cursor: Database cursor
            email: Channel email

        Returns:
            Channel data or None
        """
        try:
            logger.debug(f"Searching channel by email: {email}")

            result = ChannelSearchRepository.search_by_email(email=email)

            if result:
                channel = ChannelMapper.from_db_to_dto(result)
                return ChannelMapper.to_response(
                    data=channel,
                    status_code=200,
                    message=f"Channel with email '{email}' found"
                )
            else:
                return ChannelMapper.to_response(
                    data=None,
                    status_code=404,
                    message=f"Channel with email '{email}' not found"
                )

        except Exception as e:
            logger.error(f"Error searching by email: {e}")
            raise ChannelError(f"Failed to search by email: {str(e)}")

    # ==========================================================
    # FILTERED SEARCH
    # ==========================================================

    @staticmethod
    def search_by_vermuk(
        cursor,
        vermuk: bool,
        start: int = 0,
        length: int = 20,
    ) -> Dict[str, Any]:
        """
        Search channels by vermuk status.

        Args:
            cursor: Database cursor
            vermuk: Vermuk status
            start: Pagination offset
            length: Pagination limit

        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching channels by vermuk: {vermuk}")

            result = ChannelSearchRepository.search_channels_by_vermuk(
                vermuk=vermuk,
                start=start,
                length=length,
            )

            channels = [
                ChannelMapper.from_db_to_dto(item)
                for item in result.get('channels', [])
            ]

            return ChannelMapper.to_response(
                data={
                    'channels': [c.to_dict() for c in channels],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                },
                status_code=200,
                message=f"Found {len(channels)} channels with vermuk={vermuk}"
            )

        except Exception as e:
            logger.error(f"Error searching by vermuk: {e}")
            raise ChannelError(f"Failed to search by vermuk: {str(e)}")

    @staticmethod
    def search_by_label(
        cursor,
        label: bool,
        start: int = 0,
        length: int = 20,
    ) -> Dict[str, Any]:
        """Search channels by label status."""
        try:
            logger.debug(f"Searching channels by label: {label}")

            result = ChannelSearchRepository.search_channels_by_label(
                label=label,
                start=start,
                length=length,
            )

            channels = [
                ChannelMapper.from_db_to_dto(item)
                for item in result.get('channels', [])
            ]

            return ChannelMapper.to_response(
                data={
                    'channels': [c.to_dict() for c in channels],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                },
                status_code=200,
                message=f"Found {len(channels)} channels with label={label}"
            )
        except Exception as e:
            logger.error(f"Error searching by label: {e}")
            raise ChannelError(f"Failed to search by label: {str(e)}")

    @staticmethod
    def search_with_songs(
        cursor,
        min_songs: int = 1,
        start: int = 0,
        length: int = 20,
    ) -> Dict[str, Any]:
        """
        Search channels that have songs.

        Args:
            cursor: Database cursor
            min_songs: Minimum songs
            start: Pagination offset
            length: Pagination limit

        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching channels with songs (min: {min_songs})")

            result = ChannelSearchRepository.search_channels_with_songs(
                min_songs=min_songs,
                start=start,
                length=length,
            )

            channels = [
                ChannelMapper.from_db_to_dto(item)
                for item in result.get('channels', [])
            ]

            return ChannelMapper.to_response(
                data={
                    'channels': [c.to_dict() for c in channels],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                },
                status_code=200,
                message=f"Found {len(channels)} channels with songs"
            )

        except Exception as e:
            logger.error(f"Error searching with songs: {e}")
            raise ChannelError(f"Failed to search with songs: {str(e)}")

    # ==========================================================
    # DATATABLE
    # ==========================================================

    @staticmethod
    def datatable(
        cursor,
        draw: int = 0,
        start: int = 0,
        length: int = 10,
        search: str = "",
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
        email: Optional[str] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> Dict[str, Any]:
        """
        DataTable endpoint for channels.

        Args:
            cursor: Database cursor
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

        Returns:
            DataTable response
        """
        try:
            logger.debug(f"DataTable request: draw={draw}")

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

            # Validate filters
            filters = {
                'keyword': search,
                'vermuk': vermuk,
                'label': label,
                'email': email,
                'has_artists': has_artists,
                'has_songs': has_songs,
                'min_artists': min_artists,
                'max_artists': max_artists,
                'min_songs': min_songs,
                'max_songs': max_songs,
            }
            validated_filters = ChannelValidator.validate_filter_params(filters)

            # Validate sort
            _, order_dir = ChannelValidator.validate_sort_params(order_by, order_dir)

            # Get data
            result = ChannelSearchRepository.datatable(
                draw=draw,
                start=start,
                length=length,
                search=search,
                vermuk=vermuk,
                label=label,
                email=email,
                has_artists=has_artists,
                has_songs=has_songs,
                min_artists=min_artists,
                max_artists=max_artists,
                min_songs=min_songs,
                max_songs=max_songs,
                order_column=order_column,
                order_dir=order_dir,
            )

            # Format data rows
            data = [
                ChannelMapper.from_db_to_dto(item).to_json()
                for item in result.get('data', [])
            ]

            return {
                "draw": draw,
                "recordsTotal": ChannelSearchRepository.count_total(),
                "recordsFiltered": result.get('recordsFiltered', 0),
                "data": data,
            }

        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            return {
                "draw": draw,
                "recordsTotal": 0,
                "recordsFiltered": 0,
                "data": [],
                "error": str(e),
            }
        except Exception as e:
            logger.error(f"Error in DataTable: {e}")
            return {
                "draw": draw,
                "recordsTotal": 0,
                "recordsFiltered": 0,
                "data": [],
                "error": str(e),
            }

    # ==========================================================
    # AUTOCOMPLETE
    # ==========================================================

    @staticmethod
    def autocomplete(
        cursor,
        keyword: str,
        limit: int = 10,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """
        Autocomplete suggestions for channels.

        Args:
            cursor: Database cursor
            keyword: Search keyword
            limit: Max results
            vermuk: Optional vermuk filter

        Returns:
            Autocomplete suggestions
        """
        try:
            logger.debug(f"Autocomplete channels with keyword: {keyword}")

            suggestions = ChannelSearchRepository.suggest_channels(
                keyword=keyword,
                limit=limit,
                vermuk=vermuk,
                label=label,
            )

            return ChannelMapper.to_response(
                data=suggestions,
                status_code=200,
                message=f"Found {len(suggestions)} suggestions"
            )

        except Exception as e:
            logger.error(f"Error in autocomplete: {e}")
            raise ChannelError(f"Failed to get autocomplete suggestions: {str(e)}")

    # ==========================================================
    # ADVANCED SEARCH
    # ==========================================================

    @staticmethod
    def advanced_search(
        cursor,
        name: Optional[str] = None,
        email: Optional[str] = None,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        start: int = 0,
        length: int = 20,
    ) -> Dict[str, Any]:
        """
        Advanced search with multiple fields.

        Args:
            cursor: Database cursor
            name: Channel name
            email: Channel email
            vermuk: Vermuk status
            has_artists: Has artists
            has_songs: Has songs
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Date from
            date_to: Date to
            start: Pagination offset
            length: Pagination limit

        Returns:
            Search results
        """
        try:
            logger.debug("Performing advanced search")

            # Build filters
            filters = {}
            if name:
                filters['name'] = name
            if email:
                filters['email'] = email
            if vermuk is not None:
                filters['vermuk'] = vermuk
            if label is not None:
                filters['label'] = label
            if has_artists is not None:
                filters['has_artists'] = has_artists
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if min_artists is not None:
                filters['min_artists'] = min_artists
            if max_artists is not None:
                filters['max_artists'] = max_artists
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs
            if date_from:
                filters['date_from'] = date_from
            if date_to:
                filters['date_to'] = date_to

            # Validate filters
            validated_filters = ChannelValidator.validate_filter_params(filters)

            # Search
            result = ChannelSearchRepository.advanced_search(
                **validated_filters,
                start=start,
                length=length,
            )

            # Format results
            channels = [
                ChannelMapper.from_db_to_dto(item)
                for item in result.get('channels', [])
            ]

            return ChannelMapper.to_response(
                data={
                    'channels': [c.to_dict() for c in channels],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                    'start': start,
                    'length': length,
                },
                status_code=200,
                message=f"Found {len(channels)} channels"
            )

        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in advanced search: {e}")
            raise ChannelError(f"Failed to perform advanced search: {str(e)}")

    # ==========================================================
    # COUNT FUNCTIONS
    # ==========================================================

    @staticmethod
    def count_total(
        cursor,
    ) -> int:
        """
        Get total number of channels.

        Args:
            cursor: Database cursor

        Returns:
            Total count
        """
        try:
            return ChannelSearchRepository.count_total()
        except Exception as e:
            logger.error(f"Error counting total channels: {e}")
            raise ChannelError(f"Failed to count total channels: {str(e)}")

    @staticmethod
    def count_filtered(
        cursor,
        keyword: Optional[str] = None,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
        email: Optional[str] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
    ) -> int:
        """
        Count filtered channels.

        Args:
            cursor: Database cursor
            keyword: Search keyword
            vermuk: Filter by vermuk
            email: Filter by email
            has_artists: Has artists
            has_songs: Has songs
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs

        Returns:
            Filtered count
        """
        try:
            # Build filters
            filters = {}
            if keyword:
                filters['keyword'] = keyword
            if vermuk is not None:
                filters['vermuk'] = vermuk
            if label is not None:
                filters['label'] = label
            if email:
                filters['email'] = email
            if has_artists is not None:
                filters['has_artists'] = has_artists
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if min_artists is not None:
                filters['min_artists'] = min_artists
            if max_artists is not None:
                filters['max_artists'] = max_artists
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs

            # Validate filters
            validated_filters = ChannelValidator.validate_filter_params(filters)

            return ChannelSearchRepository.count_filtered(validated_filters)

        except Exception as e:
            logger.error(f"Error counting filtered channels: {e}")
            raise ChannelError(f"Failed to count filtered channels: {str(e)}")

    @staticmethod
    def count_by_vermuk(
        cursor,
        vermuk: bool,
    ) -> int:
        """
        Count channels by vermuk status.

        Args:
            cursor: Database cursor
            vermuk: Vermuk status

        Returns:
            Count
        """
        try:
            return ChannelSearchRepository.count_by_vermuk(vermuk)
        except Exception as e:
            logger.error(f"Error counting by vermuk: {e}")
            raise ChannelError(f"Failed to count by vermuk: {str(e)}")

    @staticmethod
    def count_with_artists(
        cursor,
    ) -> int:
        """
        Count channels that have artists.

        Args:
            cursor: Database cursor

        Returns:
            Count
        """
        try:
            return ChannelSearchRepository.count_with_artists()
        except Exception as e:
            logger.error(f"Error counting with artists: {e}")
            raise ChannelError(f"Failed to count with artists: {str(e)}")

    @staticmethod
    def count_without_artists(
        cursor,
    ) -> int:
        """
        Count channels that have no artists.

        Args:
            cursor: Database cursor

        Returns:
            Count
        """
        try:
            return ChannelSearchRepository.count_without_artists()
        except Exception as e:
            logger.error(f"Error counting without artists: {e}")
            raise ChannelError(f"Failed to count without artists: {str(e)}")

    @staticmethod
    def count_with_songs(
        cursor,
    ) -> int:
        """
        Count channels that have songs.

        Args:
            cursor: Database cursor

        Returns:
            Count
        """
        try:
            return ChannelSearchRepository.count_with_songs()
        except Exception as e:
            logger.error(f"Error counting with songs: {e}")
            raise ChannelError(f"Failed to count with songs: {str(e)}")

    @staticmethod
    def count_without_songs(
        cursor,
    ) -> int:
        """
        Count channels that have no songs.

        Args:
            cursor: Database cursor

        Returns:
            Count
        """
        try:
            return ChannelSearchRepository.count_without_songs()
        except Exception as e:
            logger.error(f"Error counting without songs: {e}")
            raise ChannelError(f"Failed to count without songs: {str(e)}")


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Main Search
    'search_channels',

    # Simple Search
    'search_by_keyword',
    'search_by_name',
    'search_by_email',

    # Filtered Search
    'search_by_vermuk',
    'search_with_songs',

    # DataTable
    'datatable',

    # Autocomplete
    'autocomplete',

    # Advanced Search
    'advanced_search',

    # Count Functions
    'count_total',
    'count_filtered',
    'count_by_vermuk',
    'count_with_artists',
    'count_without_artists',
    'count_with_songs',
    'count_without_songs',
]
