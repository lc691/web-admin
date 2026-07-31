"""
Artist Search Service - Complete Implementation

Business logic untuk search Artist dengan integrasi:
- Channels
- Songs
- DataTable support
- Autocomplete
- Advanced search
- Filter validation
"""

from typing import Optional, Dict, Any, List
import logging

from app.music.repositories.artists.search import ArtistSearchRepository
from app.music.repositories.channels.repository import ChannelRepository

from .exceptions import (
    ArtistException,
    ChannelNotFoundError,
    InvalidFilterError,
    InvalidSortError,
    InvalidPaginationError,
)
from .validator import ArtistValidator
from .mapper import ArtistMapper

logger = logging.getLogger(__name__)


class ArtistSearchService:
    """
    Service untuk search Artist.
    """
    
    # ==========================================================
    # MAIN SEARCH
    # ==========================================================
    
    @staticmethod
    def search_artists(
        cursor,
        keyword: Optional[str] = None,
        channel_id: Optional[int] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        start: int = 0,
        length: int = 20,
        order_by: str = "name",
        order_dir: str = "asc",
    ) -> Dict[str, Any]:
        """
        Search artists with filters.
        
        Args:
            cursor: Database cursor
            keyword: Search keyword
            channel_id: Filter by channel
            has_songs: Has songs
            status: Status filter
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Date from
            date_to: Date to
            start: Pagination offset
            length: Pagination limit
            order_by: Sort column
            order_dir: Sort direction
            
        Returns:
            Search results with metadata
        """
        try:
            logger.debug(f"Searching artists with keyword: {keyword}")
            
            # Build filters
            filters = {}
            if keyword:
                filters['keyword'] = keyword
            if channel_id is not None:
                filters['channel_id'] = channel_id
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if status:
                filters['status'] = status
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs
            if date_from:
                filters['date_from'] = date_from
            if date_to:
                filters['date_to'] = date_to
            
            # Validate filters
            validated_filters = ArtistValidator.validate_filter_params(filters)
            
            # Validate sort
            order_by, order_dir = ArtistValidator.validate_sort_params(
                order_by, order_dir
            )
            
            # Validate pagination
            start, length = ArtistValidator.validate_pagination_params(
                start, length, max_length=1000
            )
            
            # Search
            result = ArtistSearchRepository.search_artists(
                filters=validated_filters,
                start=start,
                length=length,
                order_by=order_by,
                descending=order_dir.lower() == "desc",
                include_stats=True,
            )
            
            # Format results
            artists = [
                ArtistMapper.from_db_to_dto(item)
                for item in result.get('artists', [])
            ]
            
            return ArtistMapper.to_response(
                data={
                    'artists': [a.to_dict() for a in artists],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                    'start': start,
                    'length': length,
                    'order_by': order_by,
                    'order_dir': order_dir,
                },
                status_code=200,
                message=f"Found {len(artists)} artists"
            )
            
        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error searching artists: {e}")
            raise ArtistException(f"Failed to search artists: {str(e)}")
    
    # ==========================================================
    # SIMPLE SEARCH
    # ==========================================================
    
    @staticmethod
    def search_by_keyword(
        cursor,
        keyword: str,
        limit: int = 20,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Simple search by keyword.
        
        Args:
            cursor: Database cursor
            keyword: Search keyword
            limit: Max results
            channel_id: Optional channel filter
            
        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching artists by keyword: {keyword}")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            results = ArtistSearchRepository.search_by_keyword(
                keyword=keyword,
                limit=limit,
                channel_id=channel_id,
            )
            
            return ArtistMapper.to_response(
                data=results,
                status_code=200,
                message=f"Found {len(results)} artists matching '{keyword}'"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error searching by keyword: {e}")
            raise ArtistException(f"Failed to search by keyword: {str(e)}")
    
    @staticmethod
    def search_by_name(
        cursor,
        name: str,
        limit: int = 20,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Search artists by name.
        
        Args:
            cursor: Database cursor
            name: Artist name
            limit: Max results
            channel_id: Optional channel filter
            
        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching artists by name: {name}")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            results = ArtistSearchRepository.search_by_name(
                name=name,
                limit=limit,
                channel_id=channel_id,
            )
            
            return ArtistMapper.to_response(
                data=results,
                status_code=200,
                message=f"Found {len(results)} artists matching '{name}'"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error searching by name: {e}")
            raise ArtistException(f"Failed to search by name: {str(e)}")
    
    @staticmethod
    def search_by_email(
        cursor,
        email: str,
    ) -> Dict[str, Any]:
        """
        Search artist by email (via channel email).
        
        Args:
            cursor: Database cursor
            email: Channel email
            
        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching artists by email: {email}")
            
            # Find channel by email
            channel = ChannelRepository.get_by_email(cursor, email)
            if not channel:
                return ArtistMapper.to_response(
                    data=[],
                    status_code=200,
                    message=f"No channel found with email '{email}'"
                )
            
            # Find artists in channel
            artists = ArtistSearchRepository.search_by_channel(cursor, channel['id'], limit=100)
            
            return ArtistMapper.to_response(
                data=artists,
                status_code=200,
                message=f"Found {len(artists)} artists in channel with email '{email}'"
            )
            
        except Exception as e:
            logger.error(f"Error searching by email: {e}")
            raise ArtistException(f"Failed to search by email: {str(e)}")
    
    # ==========================================================
    # FILTERED SEARCH
    # ==========================================================
    
    @staticmethod
    def search_by_channel(
        cursor,
        channel_id: int,
        start: int = 0,
        length: int = 20,
        search: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Search artists by channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            start: Pagination offset
            length: Pagination limit
            search: Optional search keyword
            
        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching artists by channel: {channel_id}")
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            result = ArtistSearchRepository.search_artists_by_channel(
                channel_id=channel_id,
                start=start,
                length=length,
                search=search,
            )
            
            artists = [
                ArtistMapper.from_db_to_dto(item)
                for item in result.get('artists', [])
            ]
            
            return ArtistMapper.to_response(
                data={
                    'artists': [a.to_dict() for a in artists],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                },
                status_code=200,
                message=f"Found {len(artists)} artists in channel {channel_id}"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error searching by channel: {e}")
            raise ArtistException(f"Failed to search by channel: {str(e)}")
    
    @staticmethod
    def search_with_songs(
        cursor,
        channel_id: Optional[int] = None,
        min_songs: int = 1,
        start: int = 0,
        length: int = 20,
    ) -> Dict[str, Any]:
        """
        Search artists that have songs.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            min_songs: Minimum songs
            start: Pagination offset
            length: Pagination limit
            
        Returns:
            Search results
        """
        try:
            logger.debug(f"Searching artists with songs (min: {min_songs})")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            result = ArtistSearchRepository.search_artists_with_songs(
                start=start,
                length=length,
                channel_id=channel_id,
                min_songs=min_songs,
            )
            
            artists = [
                ArtistMapper.from_db_to_dto(item)
                for item in result.get('artists', [])
            ]
            
            return ArtistMapper.to_response(
                data={
                    'artists': [a.to_dict() for a in artists],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                },
                status_code=200,
                message=f"Found {len(artists)} artists with songs"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error searching with songs: {e}")
            raise ArtistException(f"Failed to search with songs: {str(e)}")
    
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
        channel_id: Optional[int] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        order_column: int = 0,
        order_dir: str = "desc",
    ) -> Dict[str, Any]:
        """
        DataTable endpoint for artists.
        
        Args:
            cursor: Database cursor
            draw: DataTable draw counter
            start: Pagination offset
            length: Pagination limit
            search: Search keyword
            channel_id: Channel filter
            has_songs: Has songs filter
            status: Status filter
            min_songs: Minimum songs
            max_songs: Maximum songs
            order_column: Sort column index
            order_dir: Sort direction
            
        Returns:
            DataTable response
        """
        try:
            logger.debug(f"DataTable request: draw={draw}")
            
            # Validate filters
            filters = {
                'keyword': search,
                'channel_id': channel_id,
                'has_songs': has_songs,
                'status': status,
                'min_songs': min_songs,
                'max_songs': max_songs,
            }
            validated_filters = ArtistValidator.validate_filter_params(filters)
            
            # Get data
            result = ArtistSearchRepository.datatable(
                draw=draw,
                start=start,
                length=length,
                search=search,
                channel_id=channel_id,
                has_songs=has_songs,
                status=status,
                min_songs=min_songs,
                max_songs=max_songs,
                order_column=order_column,
                order_dir=order_dir,
            )
            
            # Format data rows
            data = [
                ArtistMapper.from_db_to_dto(item).to_json()
                for item in result.get('data', [])
            ]
            
            return {
                "draw": draw,
                "recordsTotal": ArtistSearchRepository.count_total(),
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
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Autocomplete suggestions for artists.
        
        Args:
            cursor: Database cursor
            keyword: Search keyword
            limit: Max results
            channel_id: Optional channel filter
            
        Returns:
            Autocomplete suggestions
        """
        try:
            logger.debug(f"Autocomplete artists with keyword: {keyword}")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            suggestions = ArtistSearchRepository.suggest_artists(
                keyword=keyword,
                limit=limit,
                channel_id=channel_id,
            )
            
            # Format for autocomplete
            formatted = [
                {
                    "id": s.get('id'),
                    "name": s.get('name'),
                    "channel_id": s.get('channel_id'),
                    "channel_name": s.get('channel_name'),
                    "song_count": s.get('song_count', 0),
                    "label": f"{s.get('name')} ({s.get('channel_name', 'Unknown')})",
                    "value": s.get('name'),
                }
                for s in suggestions
            ]
            
            return ArtistMapper.to_response(
                data=formatted,
                status_code=200,
                message=f"Found {len(formatted)} suggestions"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error in autocomplete: {e}")
            raise ArtistException(f"Failed to get autocomplete suggestions: {str(e)}")
    
    # ==========================================================
    # ADVANCED SEARCH
    # ==========================================================
    
    @staticmethod
    def advanced_search(
        cursor,
        name: Optional[str] = None,
        channel_name: Optional[str] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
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
            name: Artist name
            channel_name: Channel name
            has_songs: Has songs
            status: Status filter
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
            if channel_name:
                filters['channel_name'] = channel_name
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if status:
                filters['status'] = status
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs
            if date_from:
                filters['date_from'] = date_from
            if date_to:
                filters['date_to'] = date_to
            
            # Validate filters
            validated_filters = ArtistValidator.validate_filter_params(filters)
            
            # Search
            result = ArtistSearchRepository.advanced_search(
                **validated_filters,
                start=start,
                length=length,
            )
            
            # Format results
            artists = [
                ArtistMapper.to_dto(item)
                for item in result.get('artists', [])
            ]
            
            return ArtistMapper.to_response(
                data={
                    'artists': [a.to_dict() for a in artists],
                    'total': result.get('total', 0),
                    'filtered': result.get('filtered', 0),
                    'start': start,
                    'length': length,
                },
                status_code=200,
                message=f"Found {len(artists)} artists"
            )
            
        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=400,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error in advanced search: {e}")
            raise ArtistException(f"Failed to perform advanced search: {str(e)}")
    
    # ==========================================================
    # COUNT FUNCTIONS
    # ==========================================================
    
    @staticmethod
    def count_total(
        cursor,
    ) -> int:
        """
        Get total number of artists.
        
        Args:
            cursor: Database cursor
            
        Returns:
            Total count
        """
        try:
            return ArtistSearchRepository.count_total()
        except Exception as e:
            logger.error(f"Error counting total artists: {e}")
            raise ArtistException(f"Failed to count total artists: {str(e)}")
    
    @staticmethod
    def count_filtered(
        cursor,
        keyword: Optional[str] = None,
        channel_id: Optional[int] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
    ) -> int:
        """
        Count filtered artists.
        
        Args:
            cursor: Database cursor
            keyword: Search keyword
            channel_id: Filter by channel
            has_songs: Has songs
            status: Status filter
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Date from
            date_to: Date to
            
        Returns:
            Filtered count
        """
        try:
            # Build filters
            filters = {}
            if keyword:
                filters['keyword'] = keyword
            if channel_id is not None:
                filters['channel_id'] = channel_id
            if has_songs is not None:
                filters['has_songs'] = has_songs
            if status:
                filters['status'] = status
            if min_songs is not None:
                filters['min_songs'] = min_songs
            if max_songs is not None:
                filters['max_songs'] = max_songs
            if date_from:
                filters['date_from'] = date_from
            if date_to:
                filters['date_to'] = date_to
            
            # Validate filters
            validated_filters = ArtistValidator.validate_filter_params(filters)
            
            return ArtistSearchRepository.count_filtered(validated_filters)
            
        except Exception as e:
            logger.error(f"Error counting filtered artists: {e}")
            raise ArtistException(f"Failed to count filtered artists: {str(e)}")
    
    @staticmethod
    def count_by_channel(
        cursor,
        channel_id: int,
    ) -> int:
        """
        Count artists by channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            Count
        """
        try:
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            return ArtistSearchRepository.count_by_channel(channel_id)
            
        except ChannelNotFoundError as e:
            logger.error(f"Channel not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error counting by channel: {e}")
            raise ArtistException(f"Failed to count by channel: {str(e)}")
    
    @staticmethod
    def count_with_songs(
        cursor,
        channel_id: Optional[int] = None,
    ) -> int:
        """
        Count artists that have songs.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            
        Returns:
            Count
        """
        try:
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            return ArtistSearchRepository.count_with_songs(channel_id)
            
        except ChannelNotFoundError as e:
            logger.error(f"Channel not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error counting with songs: {e}")
            raise ArtistException(f"Failed to count with songs: {str(e)}")
    
    @staticmethod
    def count_without_songs(
        cursor,
        channel_id: Optional[int] = None,
    ) -> int:
        """
        Count artists that have no songs.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            
        Returns:
            Count
        """
        try:
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            return ArtistSearchRepository.count_without_songs(channel_id)
            
        except ChannelNotFoundError as e:
            logger.error(f"Channel not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Error counting without songs: {e}")
            raise ArtistException(f"Failed to count without songs: {str(e)}")


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Main Search
    'search_artists',
    
    # Simple Search
    'search_by_keyword',
    'search_by_name',
    'search_by_email',
    
    # Filtered Search
    'search_by_channel',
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
    'count_by_channel',
    'count_with_songs',
    'count_without_songs',
]