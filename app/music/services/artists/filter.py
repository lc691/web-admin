"""
Artist Filter Service - Complete Implementation

Business logic untuk filter Artist dengan integrasi:
- Channels
- Songs
- Filter options
- Filter validation
- Filter builders
- Dynamic filters
"""

from typing import Optional, Dict, Any, List
import logging

from app.music.repositories.artists.filter import ArtistFiltersRepository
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


class ArtistFilterService:
    """
    Service untuk filter Artist.
    """
    
    # ==========================================================
    # FILTER OPTIONS
    # ==========================================================
    
    @staticmethod
    def get_filter_options(
        cursor,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get all available filter options for UI.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            
        Returns:
            Filter options with summary
        """
        try:
            logger.debug("Getting filter options")
            
            # Get filter options from repository
            options = ArtistFiltersRepository.get_artist_filters(
                cursor,
                channel_id=channel_id,
            )
            
            # Get summary
            summary = ArtistFiltersRepository.get_filter_summary(cursor)
            
            result = {
                "options": options,
                "summary": summary,
            }
            
            return ArtistMapper.to_response(
                data=result,
                status_code=200,
                message="Filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting filter options: {e}")
            raise ArtistException(f"Failed to get filter options: {str(e)}")
    
    @staticmethod
    def get_channel_filter_options(
        cursor,
        include_all: bool = True,
        with_artists_only: bool = False,
    ) -> Dict[str, Any]:
        """
        Get channel filter options for artists.
        
        Args:
            cursor: Database cursor
            include_all: Include "All" option
            with_artists_only: Only channels with artists
            
        Returns:
            Channel filter options
        """
        try:
            logger.debug("Getting channel filter options")
            
            options = ArtistFiltersRepository.get_channel_filters(
                cursor,
                include_all=include_all,
                with_artists_only=with_artists_only,
            )
            
            return ArtistMapper.to_response(
                data=options,
                status_code=200,
                message="Channel filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting channel filter options: {e}")
            raise ArtistException(f"Failed to get channel filter options: {str(e)}")
    
    @staticmethod
    def get_status_filter_options(
        cursor,
        include_all: bool = True,
        grouped: bool = False,
    ) -> Dict[str, Any]:
        """
        Get status filter options for artists.
        
        Args:
            cursor: Database cursor
            include_all: Include "All" option
            grouped: Return grouped by category
            
        Returns:
            Status filter options
        """
        try:
            logger.debug("Getting status filter options")
            
            options = ArtistFiltersRepository.get_status_filters(
                cursor,
                include_all=include_all,
                grouped=grouped,
            )
            
            return ArtistMapper.to_response(
                data=options,
                status_code=200,
                message="Status filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting status filter options: {e}")
            raise ArtistException(f"Failed to get status filter options: {str(e)}")
    
    @staticmethod
    def get_has_songs_filter_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get "has songs" filter options.
        
        Args:
            cursor: Database cursor
            
        Returns:
            Has songs filter options
        """
        try:
            logger.debug("Getting has songs filter options")
            
            options = ArtistFiltersRepository.get_has_songs_filters(cursor)
            
            return ArtistMapper.to_response(
                data=options,
                status_code=200,
                message="Has songs filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting has songs filter options: {e}")
            raise ArtistException(f"Failed to get has songs filter options: {str(e)}")
    
    @staticmethod
    def get_song_count_filter_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get song count filter options.
        
        Args:
            cursor: Database cursor
            
        Returns:
            Song count filter options
        """
        try:
            logger.debug("Getting song count filter options")
            
            options = ArtistFiltersRepository.get_song_count_filter_options(cursor)
            
            return ArtistMapper.to_response(
                data=options,
                status_code=200,
                message="Song count filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting song count filter options: {e}")
            raise ArtistException(f"Failed to get song count filter options: {str(e)}")
    
    @staticmethod
    def get_date_filter_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get date filter options.
        
        Args:
            cursor: Database cursor
            
        Returns:
            Date filter options
        """
        try:
            logger.debug("Getting date filter options")
            
            date_range = ArtistFiltersRepository.get_date_filter_options(cursor)
            
            return ArtistMapper.to_response(
                data=date_range,
                status_code=200,
                message="Date filter options retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting date filter options: {e}")
            raise ArtistException(f"Failed to get date filter options: {str(e)}")
    
    @staticmethod
    def get_dynamic_channel_stats(
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Get dynamic statistics for a specific channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            Dynamic channel stats
        """
        try:
            logger.debug(f"Getting dynamic stats for channel {channel_id}")
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            stats = ArtistFiltersRepository.get_dynamic_channel_filter(
                cursor,
                channel_id=channel_id,
            )
            
            return ArtistMapper.to_response(
                data=stats,
                status_code=200,
                message=f"Dynamic stats for channel {channel_id} retrieved successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting dynamic stats for {channel_id}: {e}")
            raise ArtistException(f"Failed to get dynamic stats: {str(e)}")
    
    @staticmethod
    def get_filter_summary(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get summary of filter counts.
        
        Args:
            cursor: Database cursor
            
        Returns:
            Filter summary
        """
        try:
            logger.debug("Getting filter summary")
            
            summary = ArtistFiltersRepository.get_filter_summary(cursor)
            
            return ArtistMapper.to_response(
                data=summary,
                status_code=200,
                message="Filter summary retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting filter summary: {e}")
            raise ArtistException(f"Failed to get filter summary: {str(e)}")
    
    # ==========================================================
    # FILTER BUILDERS
    # ==========================================================
    
    @staticmethod
    def build_filter_params(
        keyword: Optional[str] = None,
        channel_id: Optional[int] = None,
        has_songs: Optional[bool] = None,
        status: Optional[str] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        exclude_ids: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        Build filter parameters from individual arguments.
        
        Args:
            keyword: Search keyword
            channel_id: Filter by channel
            has_songs: Has songs
            status: Status filter
            min_songs: Minimum songs
            max_songs: Maximum songs
            date_from: Date from
            date_to: Date to
            exclude_ids: Exclude IDs
            
        Returns:
            Filter parameters dict
        """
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
        if exclude_ids:
            filters['exclude_ids'] = exclude_ids
        
        return filters
    
    @staticmethod
    def build_filter_from_request(
        request_params: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Build filter parameters from request dict.
        
        Args:
            request_params: Request parameters dict
            
        Returns:
            Filter parameters dict
        """
        return ArtistFiltersRepository.build_filter_from_query_params(
            request_params
        )
    
    @staticmethod
    def build_filter_from_form(
        form_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Build filter parameters from form data.
        
        Args:
            form_data: Form data dict
            
        Returns:
            Filter parameters dict
        """
        filters = {}
        
        # Keyword
        if form_data.get('search'):
            filters['keyword'] = form_data['search']
        
        # Channel ID
        if form_data.get('channel_id'):
            filters['channel_id'] = int(form_data['channel_id'])
        
        # Has songs
        if form_data.get('has_songs') is not None:
            has_songs = form_data['has_songs']
            if has_songs in ('true', 'on', '1', 'yes'):
                filters['has_songs'] = True
            elif has_songs in ('false', 'off', '0', 'no'):
                filters['has_songs'] = False
        
        # Status
        if form_data.get('status'):
            filters['status'] = form_data['status']
        
        # Min/Max songs
        if form_data.get('min_songs'):
            filters['min_songs'] = int(form_data['min_songs'])
        if form_data.get('max_songs'):
            filters['max_songs'] = int(form_data['max_songs'])
        
        # Date range
        if form_data.get('date_from'):
            filters['date_from'] = form_data['date_from']
        if form_data.get('date_to'):
            filters['date_to'] = form_data['date_to']
        
        return filters
    
    # ==========================================================
    # FILTER VALIDATION
    # ==========================================================
    
    @staticmethod
    def validate_filters(
        filters: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Validate filter parameters.
        
        Args:
            filters: Filter parameters
            
        Returns:
            Validated filter parameters
            
        Raises:
            InvalidFilterError: If validation fails
        """
        try:
            return ArtistValidator.validate_filter_params(filters)
        except (InvalidFilterError, InvalidSortError, InvalidPaginationError) as e:
            logger.warning(f"Filter validation failed: {e}")
            raise
    
    # ==========================================================
    # FILTER HELPERS
    # ==========================================================
    
    @staticmethod
    def is_filter_active(
        filters: Dict[str, Any],
    ) -> bool:
        """
        Check if any filter is active.
        
        Args:
            filters: Filter parameters
            
        Returns:
            True if any filter is active
        """
        active_fields = [
            'keyword', 'channel_id', 'has_songs', 'status',
            'min_songs', 'max_songs',
            'date_from', 'date_to',
            'exclude_ids'
        ]
        
        for field in active_fields:
            value = filters.get(field)
            if value is not None and value != '' and value != []:
                return True
        
        return False
    
    @staticmethod
    def get_active_filter_count(
        filters: Dict[str, Any],
    ) -> int:
        """
        Get count of active filters.
        
        Args:
            filters: Filter parameters
            
        Returns:
            Number of active filters
        """
        count = 0
        active_fields = [
            'keyword', 'channel_id', 'has_songs', 'status',
            'min_songs', 'max_songs',
            'date_from', 'date_to',
            'exclude_ids'
        ]
        
        for field in active_fields:
            value = filters.get(field)
            if value is not None and value != '' and value != []:
                count += 1
        
        return count
    
    @staticmethod
    def get_filter_display(
        filters: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Get human-readable display of active filters.
        
        Args:
            filters: Filter parameters
            
        Returns:
            List of active filters with labels
        """
        from app.music.constants import get_status_label
        
        display = []
        
        if filters.get('keyword'):
            display.append({
                'field': 'keyword',
                'label': 'Search',
                'value': filters['keyword'],
            })
        
        if filters.get('channel_id'):
            # Get channel name
            channel_name = f"ID: {filters['channel_id']}"
            try:
                from app.core.database import get_dict_cursor
                with get_dict_cursor() as (cursor, _):
                    cursor.execute("SELECT name FROM channels WHERE id = %s", (filters['channel_id'],))
                    row = cursor.fetchone()
                    if row:
                        channel_name = row['name']
            except:
                pass
            display.append({
                'field': 'channel_id',
                'label': 'Channel',
                'value': channel_name,
            })
        
        if filters.get('has_songs') is not None:
            display.append({
                'field': 'has_songs',
                'label': 'Has Songs',
                'value': 'Yes' if filters['has_songs'] else 'No',
            })
        
        if filters.get('status'):
            display.append({
                'field': 'status',
                'label': 'Status',
                'value': get_status_label(filters['status']),
            })
        
        if filters.get('min_songs') is not None:
            display.append({
                'field': 'min_songs',
                'label': 'Min Songs',
                'value': filters['min_songs'],
            })
        
        if filters.get('max_songs') is not None:
            display.append({
                'field': 'max_songs',
                'label': 'Max Songs',
                'value': filters['max_songs'],
            })
        
        if filters.get('date_from'):
            display.append({
                'field': 'date_from',
                'label': 'Date From',
                'value': filters['date_from'],
            })
        
        if filters.get('date_to'):
            display.append({
                'field': 'date_to',
                'label': 'Date To',
                'value': filters['date_to'],
            })
        
        return display


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Filter Options
    'get_filter_options',
    'get_channel_filter_options',
    'get_status_filter_options',
    'get_has_songs_filter_options',
    'get_song_count_filter_options',
    'get_date_filter_options',
    'get_filter_summary',
    
    # Dynamic
    'get_dynamic_channel_stats',
    
    # Builders
    'build_filter_params',
    'build_filter_from_request',
    'build_filter_from_form',
    
    # Validation
    'validate_filters',
    
    # Helpers
    'is_filter_active',
    'get_active_filter_count',
    'get_filter_display',
]