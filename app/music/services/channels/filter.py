"""
Channel Filter Service - Complete Implementation

Business logic untuk filter Channel dengan integrasi:
- Artists
- Songs
- Filter options
- Filter validation
- Filter builders
- Dynamic filters
"""

from typing import Optional, Dict, Any, List
import logging

from app.music.repositories.channels.filter import ChannelFiltersRepository


from .exceptions import (
    ChannelError,
    InvalidFilterError,
    InvalidSortError,
    InvalidPaginationError,
    ChannelNotFoundError,
)
from .validator import ChannelValidator
from .mapper import ChannelMapper

logger = logging.getLogger(__name__)


class ChannelFilterService:
    """
    Service untuk filter Channel.
    """

    # ==========================================================
    # FILTER OPTIONS
    # ==========================================================

    @staticmethod
    def get_filter_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get all available filter options for UI.

        Args:
            cursor: Database cursor

        Returns:
            Filter options with summary
        """
        try:
            logger.debug("Getting filter options")

            options = ChannelFiltersRepository.get_channel_filters()
            summary = ChannelFiltersRepository.get_filter_summary()

            result = {
                "options": options,
                "summary": summary,
            }

            return ChannelMapper.to_response(
                data=result,
                status_code=200,
                message="Filter options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting filter options: {e}")
            raise ChannelError(f"Failed to get filter options: {str(e)}")

    @staticmethod
    def get_vermuk_options(
        cursor,
        include_all: bool = True,
    ) -> Dict[str, Any]:
        """
        Get Vermuk filter options.

        Args:
            cursor: Database cursor
            include_all: Include "All" option

        Returns:
            Vermuk filter options
        """
        try:
            logger.debug("Getting Vermuk filter options")

            options = ChannelFiltersRepository.get_vermuk_filters(include_all=include_all)

            return ChannelMapper.to_response(
                data=options,
                status_code=200,
                message="Vermuk options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Vermuk options: {e}")
            raise ChannelError(f"Failed to get Vermuk options: {str(e)}")

    @staticmethod
    def get_label_options(
        cursor,
        include_all: bool = True,
    ) -> Dict[str, Any]:
        """
        Get Label filter options.

        Label merupakan status independen dari vermuk.
        """
        try:
            logger.debug("Getting Label filter options")

            options = ChannelFiltersRepository.get_label_filters(
                include_all=include_all
            )

            return ChannelMapper.to_response(
                data=options,
                status_code=200,
                message="Label options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Label options: {e}")
            raise ChannelError(f"Failed to get Label options: {str(e)}")

    @staticmethod
    def get_has_artists_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get "has artists" filter options.

        Args:
            cursor: Database cursor

        Returns:
            Has artists filter options
        """
        try:
            logger.debug("Getting has artists filter options")

            options = ChannelFiltersRepository.get_has_artists_filters()

            return ChannelMapper.to_response(
                data=options,
                status_code=200,
                message="Has artists options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting has artists options: {e}")
            raise ChannelError(f"Failed to get has artists options: {str(e)}")

    @staticmethod
    def get_has_songs_options(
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

            options = ChannelFiltersRepository.get_has_songs_filters()

            return ChannelMapper.to_response(
                data=options,
                status_code=200,
                message="Has songs options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting has songs options: {e}")
            raise ChannelError(f"Failed to get has songs options: {str(e)}")

    @staticmethod
    def get_date_options(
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

            date_range = ChannelFiltersRepository.get_date_filter_options()
            predefined = ChannelFiltersRepository.get_predefined_date_filters()

            result = {
                "date_range": date_range,
                "predefined_dates": predefined,
            }

            return ChannelMapper.to_response(
                data=result,
                status_code=200,
                message="Date options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting date options: {e}")
            raise ChannelError(f"Failed to get date options: {str(e)}")

    @staticmethod
    def get_stats_options(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get statistics-based filter options.

        Args:
            cursor: Database cursor

        Returns:
            Statistics filter options
        """
        try:
            logger.debug("Getting statistics filter options")

            options = ChannelFiltersRepository.get_stats_filter_options()

            return ChannelMapper.to_response(
                data=options,
                status_code=200,
                message="Statistics options retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting stats options: {e}")
            raise ChannelError(f"Failed to get stats options: {str(e)}")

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

            summary = ChannelFiltersRepository.get_filter_summary()

            return ChannelMapper.to_response(
                data=summary,
                status_code=200,
                message="Filter summary retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting filter summary: {e}")
            raise ChannelError(f"Failed to get filter summary: {str(e)}")

    # ==========================================================
    # DYNAMIC FILTERS
    # ==========================================================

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
            ChannelValidator.validate_channel_exists(cursor, channel_id)

            stats = ChannelFiltersRepository.get_dynamic_channel_stats(channel_id=channel_id)

            return ChannelMapper.to_response(
                data=stats,
                status_code=200,
                message=f"Dynamic stats for channel {channel_id} retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting dynamic stats for {channel_id}: {e}")
            raise ChannelError(f"Failed to get dynamic stats: {str(e)}")

    # ==========================================================
    # FILTER BUILDERS
    # ==========================================================

    @staticmethod
    def build_filter_params(
        keyword: Optional[str] = None,
        vermuk: Optional[bool] = None,
        label: Optional[bool] = None,
        email: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        has_artists: Optional[bool] = None,
        has_songs: Optional[bool] = None,
        min_artists: Optional[int] = None,
        max_artists: Optional[int] = None,
        min_songs: Optional[int] = None,
        max_songs: Optional[int] = None,
        exclude_ids: Optional[List[int]] = None,
    ) -> Dict[str, Any]:
        """
        Build filter parameters from individual arguments.

        Args:
            keyword: Search keyword
            vermuk: Filter by vermuk status
            label: Filter by label status (independent from vermuk)
            email: Filter by email
            date_from: Date from
            date_to: Date to
            has_artists: Has artists
            has_songs: Has songs
            min_artists: Minimum artists
            max_artists: Maximum artists
            min_songs: Minimum songs
            max_songs: Maximum songs
            exclude_ids: Exclude IDs

        Returns:
            Filter parameters dict
        """
        filters = {}

        if keyword:
            filters['keyword'] = keyword
        if vermuk is not None:
            filters['vermuk'] = vermuk
        if label is not None:
            filters['label'] = label
        if email:
            filters['email'] = email
        if date_from:
            filters['date_from'] = date_from
        if date_to:
            filters['date_to'] = date_to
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
        return ChannelFiltersRepository.build_filter_from_query_params(request_params)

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
        return ChannelFiltersRepository.build_filter_from_form_data(form_data)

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
            return ChannelValidator.validate_filter_params(filters)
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
            'keyword', 'vermuk', 'label', 'email',
            'date_from', 'date_to',
            'has_artists', 'has_songs',
            'min_artists', 'max_artists',
            'min_songs', 'max_songs',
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
            'keyword', 'vermuk', 'label', 'email',
            'date_from', 'date_to',
            'has_artists', 'has_songs',
            'min_artists', 'max_artists',
            'min_songs', 'max_songs',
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
        display = []

        if filters.get('keyword'):
            display.append({
                'field': 'keyword',
                'label': 'Search',
                'value': filters['keyword'],
            })

        if filters.get('vermuk') is not None:
            display.append({
                'field': 'vermuk',
                'label': 'Status',
                'value': 'Vermuk' if filters['vermuk'] else 'Normal',
            })

        if filters.get('label') is not None:
            display.append({
                'field': 'label',
                'label': 'Label',
                'value': 'Label' if filters['label'] else 'No Label',
            })

        if filters.get('email'):
            display.append({
                'field': 'email',
                'label': 'Email',
                'value': filters['email'],
            })

        if filters.get('has_artists') is not None:
            display.append({
                'field': 'has_artists',
                'label': 'Has Artists',
                'value': 'Yes' if filters['has_artists'] else 'No',
            })

        if filters.get('has_songs') is not None:
            display.append({
                'field': 'has_songs',
                'label': 'Has Songs',
                'value': 'Yes' if filters['has_songs'] else 'No',
            })

        if filters.get('min_artists') is not None:
            display.append({
                'field': 'min_artists',
                'label': 'Min Artists',
                'value': filters['min_artists'],
            })

        if filters.get('max_artists') is not None:
            display.append({
                'field': 'max_artists',
                'label': 'Max Artists',
                'value': filters['max_artists'],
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
    'get_vermuk_options',
    'get_label_options',
    'get_has_artists_options',
    'get_has_songs_options',
    'get_date_options',
    'get_stats_options',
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
