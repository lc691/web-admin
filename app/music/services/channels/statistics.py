"""
Channel Statistics Service - Complete Implementation

Business logic untuk statistik Channel dengan integrasi:
- Artists
- Songs
- Dashboard statistics
- Channel-specific statistics
- Activity scoring
- Time-series analysis
- Comparative analysis
"""

from typing import Optional, Dict, Any, List
import logging

from app.music.repositories.channels.statistics import ChannelStatisticsRepository
from app.music.repositories.artists.statistics import ArtistStatisticsRepository
from app.music.repositories.songs.statistics import SongStatisticsRepository
from app.music.repositories.channels.repository import ChannelRepository

from .exceptions import (
    ChannelNotFoundError,
    ChannelError,
    ChannelsNotFoundError,
)
from .validator import ChannelValidator
from .mapper import ChannelMapper

logger = logging.getLogger(__name__)


class ChannelStatisticsService:
    """
    Service untuk statistik Channel.
    """

    # =====================================================
    # DASHBOARD STATISTICS
    # =====================================================

    @staticmethod
    def get_dashboard_statistics(
        cursor,
        detailed: bool = False,
    ) -> Dict[str, Any]:
        """
        Get comprehensive dashboard statistics for channels.

        Args:
            cursor: Database cursor
            detailed: Include detailed breakdown

        Returns:
            Dashboard statistics
        """
        try:
            logger.debug("Getting dashboard statistics")

            if detailed:
                stats_data = ChannelStatisticsRepository.get_statistics(cursor, detailed=True)
            else:
                stats_data = ChannelStatisticsRepository.get_statistics_simple(cursor)

            # Get additional artist stats
            artist_stats = ArtistStatisticsRepository.get_statistics_simple(cursor)

            # Get song stats
            song_stats = SongStatisticsRepository.get_statistics(cursor)

            # Merge statistics
            result = {
                "channels": stats_data,
                "artists": artist_stats,
                "songs": song_stats,
            }

            return ChannelMapper.to_response(
                data=result,
                status_code=200,
                message="Dashboard statistics retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting dashboard statistics: {e}")
            raise ChannelError(f"Failed to get dashboard statistics: {str(e)}")

    @staticmethod
    def get_channel_statistics(
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Get detailed statistics for a specific channel.

        Args:
            cursor: Database cursor
            channel_id: Channel ID

        Returns:
            Channel statistics
        """
        try:
            logger.debug(f"Getting statistics for channel {channel_id}")

            # Validate channel exists
            ChannelValidator.validate_channel_exists(cursor, channel_id)

            # Get channel stats
            stats_data = ChannelStatisticsRepository.get_channel_statistics(cursor, channel_id)

            if stats_data is None:
                raise ChannelNotFoundError(channel_id=channel_id)

            # Get additional artist stats for this channel
            artist_stats = ArtistStatisticsRepository.get_channel_statistics(cursor, channel_id)

            # Get song stats for this channel
            song_stats = SongStatisticsRepository.get_statistics(cursor, channel_id=channel_id)

            # Merge
            result = {
                "channel": stats_data,
                "artists": artist_stats,
                "songs": song_stats,
            }

            return ChannelMapper.to_response(
                data=result,
                status_code=200,
                message=f"Statistics for channel {channel_id} retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting channel statistics for {channel_id}: {e}")
            raise ChannelError(f"Failed to get channel statistics: {str(e)}")

    # =====================================================
    # VERMUK STATISTICS
    # =====================================================

    @staticmethod
    def get_vermuk_statistics(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get Vermuk statistics for channels.

        Args:
            cursor: Database cursor

        Returns:
            Vermuk statistics
        """
        try:
            logger.debug("Getting Vermuk statistics")

            stats = ChannelStatisticsRepository.get_vermuk_statistics(cursor)

            return ChannelMapper.to_response(
                data=stats,
                status_code=200,
                message="Vermuk statistics retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Vermuk statistics: {e}")
            raise ChannelError(f"Failed to get Vermuk statistics: {str(e)}")

    @staticmethod
    def get_vermuk_comparison(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get comparison between Vermuk and Normal channels.

        Args:
            cursor: Database cursor

        Returns:
            Comparison data
        """
        try:
            logger.debug("Getting Vermuk comparison")

            comparison = ChannelStatisticsRepository.get_vermuk_comparison(cursor)

            return ChannelMapper.to_response(
                data=comparison,
                status_code=200,
                message="Vermuk comparison retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Vermuk comparison: {e}")
            raise ChannelError(f"Failed to get Vermuk comparison: {str(e)}")


    # =====================================================
    # LABEL STATISTICS
    # =====================================================

    @staticmethod
    def get_label_statistics(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get Label statistics for channels.

        Args:
            cursor: Database cursor

        Returns:
            Label statistics
        """
        try:
            logger.debug("Getting Label statistics")

            stats = ChannelStatisticsRepository.get_label_statistics(cursor)

            return ChannelMapper.to_response(
                data=stats,
                status_code=200,
                message="Label statistics retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Label statistics: {e}")
            raise ChannelError(f"Failed to get Label statistics: {str(e)}")

    @staticmethod
    def get_label_comparison(
        cursor,
    ) -> Dict[str, Any]:
        """
        Get comparison between Label and Non-label channels.

        Args:
            cursor: Database cursor

        Returns:
            Comparison data
        """
        try:
            logger.debug("Getting Label comparison")

            comparison = ChannelStatisticsRepository.get_label_comparison(cursor)

            return ChannelMapper.to_response(
                data=comparison,
                status_code=200,
                message="Label comparison retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting Label comparison: {e}")
            raise ChannelError(f"Failed to get Label comparison: {str(e)}")

    # =====================================================
    # ACTIVITY SCORE
    # =====================================================

    @staticmethod
    def get_activity_score(
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Get activity score for a channel.

        Args:
            cursor: Database cursor
            channel_id: Channel ID

        Returns:
            Activity score data
        """
        try:
            logger.debug(f"Getting activity score for channel {channel_id}")

            # Validate channel exists
            ChannelValidator.validate_channel_exists(cursor, channel_id)

            # Get activity data
            activity_data = ChannelStatisticsRepository.get_channel_activity_score(
                cursor, channel_id
            )

            if activity_data is None:
                raise ChannelNotFoundError(channel_id=channel_id)

            # Get channel name
            channel = ChannelRepository.get_by_id(cursor, channel_id)
            channel_name = channel.get('name', 'Unknown') if channel else 'Unknown'

            # Convert to DTO
            activity_dto = ChannelMapper.from_activity_to_dto(
                activity_data, channel_name
            )

            return ChannelMapper.to_response(
                data=activity_dto.to_dict(),
                status_code=200,
                message="Activity score retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting activity score for {channel_id}: {e}")
            raise ChannelError(f"Failed to get activity score: {str(e)}")

    # =====================================================
    # TOP CHANNELS
    # =====================================================

    @staticmethod
    def get_top_channels(
        cursor,
        limit: int = 10,
        min_songs: int = 1,
        order_by: str = "song_count",
    ) -> Dict[str, Any]:
        """
        Get top channels by various metrics.

        Args:
            cursor: Database cursor
            limit: Number of channels
            min_songs: Minimum songs
            order_by: Sort column (song_count, artist_count, uploaded_songs)

        Returns:
            Top channels
        """
        try:
            logger.debug(f"Getting top {limit} channels")

            top_channels = ChannelStatisticsRepository.get_top_channels(
                cursor,
                limit=limit,
                min_songs=min_songs,
                order_by=order_by,
            )

            return ChannelMapper.to_response(
                data=top_channels,
                status_code=200,
                message=f"Top {len(top_channels)} channels retrieved successfully"
            )

        except Exception as e:
            logger.error(f"Error getting top channels: {e}")
            raise ChannelError(f"Failed to get top channels: {str(e)}")

    # =====================================================
    # STATUS BREAKDOWN
    # =====================================================

    @staticmethod
    def get_status_breakdown(
        cursor,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get status breakdown for all channels or a specific channel.

        Args:
            cursor: Database cursor
            channel_id: Optional channel ID filter

        Returns:
            Status breakdown
        """
        try:
            logger.debug(f"Getting status breakdown for channel {channel_id}")

            if channel_id:
                # Validate channel exists
                ChannelValidator.validate_channel_exists(cursor, channel_id)
                breakdown = ChannelStatisticsRepository.get_status_statistics(
                    cursor, channel_id
                )
            else:
                breakdown = ChannelStatisticsRepository.get_status_statistics(cursor)

            return ChannelMapper.to_response(
                data=breakdown,
                status_code=200,
                message="Status breakdown retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting status breakdown: {e}")
            raise ChannelError(f"Failed to get status breakdown: {str(e)}")

    # =====================================================
    # COMPARE CHANNELS
    # =====================================================

    @staticmethod
    def compare_channels(
        cursor,
        channel_ids: List[int],
    ) -> Dict[str, Any]:
        """
        Compare multiple channels.

        Args:
            cursor: Database cursor
            channel_ids: List of channel IDs to compare

        Returns:
            Comparison data
        """
        try:
            if not channel_ids:
                return ChannelMapper.to_error_response(
                    error="No channel IDs provided",
                    status_code=400
                )

            if len(channel_ids) < 2:
                return ChannelMapper.to_error_response(
                    error="At least 2 channels required for comparison",
                    status_code=400
                )

            # Validate channels exist
            ChannelValidator.validate_channels_exist(cursor, channel_ids)

            # Get comparison data
            comparison = ChannelStatisticsRepository.compare_channels(
                cursor, channel_ids
            )

            return ChannelMapper.to_response(
                data=comparison,
                status_code=200,
                message="Channel comparison retrieved successfully"
            )

        except ChannelsNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error comparing channels: {e}")
            raise ChannelError(f"Failed to compare channels: {str(e)}")

    # =====================================================
    # GROWTH DATA
    # =====================================================

    @staticmethod
    def get_growth_data(
        cursor,
        channel_id: int,
        months: int = 12,
    ) -> Dict[str, Any]:
        """
        Get channel growth data.

        Args:
            cursor: Database cursor
            channel_id: Channel ID
            months: Number of months

        Returns:
            Growth data
        """
        try:
            logger.debug(f"Getting growth data for channel {channel_id}")

            ChannelValidator.validate_channel_exists(cursor, channel_id)

            growth_data = ChannelStatisticsRepository.get_growth_data(
                cursor,
                channel_id=channel_id,
                months=months,
            )

            return ChannelMapper.to_response(
                data=growth_data,
                status_code=200,
                message="Growth data retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting growth data for {channel_id}: {e}")
            raise ChannelError(f"Failed to get growth data: {str(e)}")

    # =====================================================
    # DAILY STATISTICS
    # =====================================================

    @staticmethod
    def get_daily_statistics(
        cursor,
        days: int = 30,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get daily statistics for channels.

        Args:
            cursor: Database cursor
            days: Number of days
            channel_id: Optional channel filter

        Returns:
            Daily statistics
        """
        try:
            logger.debug(f"Getting daily statistics for last {days} days")

            if channel_id:
                ChannelValidator.validate_channel_exists(cursor, channel_id)

            daily_stats = ChannelStatisticsRepository.get_daily_activity(
                cursor,
                days=days,
                channel_id=channel_id,
            )

            return ChannelMapper.to_response(
                data=daily_stats,
                status_code=200,
                message="Daily statistics retrieved successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting daily statistics: {e}")
            raise ChannelError(f"Failed to get daily statistics: {str(e)}")

    # =====================================================
    # EXPORT STATISTICS
    # =====================================================

    @staticmethod
    def export_statistics(
        cursor,
        channel_id: int,
        include_artists: bool = True,
        include_songs: bool = True,
    ) -> Dict[str, Any]:
        """
        Export complete channel statistics.

        Args:
            cursor: Database cursor
            channel_id: Channel ID
            include_artists: Include artists
            include_songs: Include songs

        Returns:
            Complete channel data
        """
        try:
            logger.debug(f"Exporting statistics for channel {channel_id}")

            ChannelValidator.validate_channel_exists(cursor, channel_id)

            export_data = ChannelStatisticsRepository.export_channel_data(
                cursor,
                channel_id=channel_id,
                include_artists=include_artists,
                include_songs=include_songs,
            )

            return ChannelMapper.to_response(
                data=export_data,
                status_code=200,
                message=f"Statistics for channel {channel_id} exported successfully"
            )

        except ChannelNotFoundError as e:
            return ChannelMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error exporting statistics for {channel_id}: {e}")
            raise ChannelError(f"Failed to export statistics: {str(e)}")
