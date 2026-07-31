"""
Artist Statistics Service - Complete Implementation

Business logic untuk statistik Artist dengan integrasi:
- Channels
- Songs
- Dashboard statistics
- Artist-specific statistics
- Channel statistics
- Activity scoring
- Time-series analysis
- Top rankings

Service ini menggunakan repository layer dan mapper untuk formatting.
"""

from typing import Optional, Dict, Any, List
import logging
from datetime import datetime

from app.music.repositories.artists.statistics import ArtistStatisticsRepository
from app.music.repositories.artists.repository import ArtistRepository
from app.music.repositories.channels.repository import ChannelRepository
from app.music.repositories.songs.statistics import SongStatisticsRepository

from .exceptions import (
    ArtistNotFoundError,
    ChannelNotFoundError,
    ArtistDatabaseError,

)
from .validator import ArtistValidator
from .mapper import ArtistMapper

logger = logging.getLogger(__name__)


class ArtistStatisticsService:
    """
    Service untuk statistik Artist.
    """
    
    # ==========================================================
    # DASHBOARD STATISTICS
    # ==========================================================
    
    @staticmethod
    def get_dashboard_statistics(
        cursor,
        channel_id: Optional[int] = None,
        detailed: bool = False,
    ) -> Dict[str, Any]:
        """
        Get comprehensive dashboard statistics for artists.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            detailed: Include detailed breakdown
            
        Returns:
            Dashboard statistics
        """
        try:
            logger.debug(f"Getting dashboard statistics, channel={channel_id}")
            
            # Get artist stats
            if detailed:
                stats_data = ArtistStatisticsRepository.get_statistics(
                    cursor,
                    channel_id=channel_id,
                )
            else:
                stats_data = ArtistStatisticsRepository.get_statistics_simple(cursor)
            
            # Get additional song stats
            song_stats = SongStatisticsRepository.get_statistics(cursor, channel_id=channel_id, detailed=detailed)
            
            # Get channel info if channel_id provided
            channel_info = None
            if channel_id:
                channel = ChannelRepository.get_by_id(cursor, channel_id)
                if channel:
                    channel_info = {
                        'id': channel.get('id'),
                        'name': channel.get('name'),
                        'vermuk': channel.get('vermuk', False),
                    }
            
            # Merge statistics
            result = {
                "artists": stats_data,
                "songs": song_stats,
                "channel": channel_info,
                "timestamp": datetime.now().isoformat(),
            }
            
            return ArtistMapper.to_response(
                data=result,
                status_code=200,
                message="Dashboard statistics retrieved successfully"
            )
            
        except Exception as e:
            logger.error(f"Error getting dashboard statistics: {e}")
            raise ArtistDatabaseError(f"Failed to get dashboard statistics: {str(e)}")
    
    @staticmethod
    def get_artist_statistics(
        cursor,
        artist_id: int,
    ) -> Dict[str, Any]:
        """
        Get detailed statistics for a specific artist.
        
        Args:
            cursor: Database cursor
            artist_id: Artist ID
            
        Returns:
            Artist statistics
        """
        try:
            logger.debug(f"Getting statistics for artist {artist_id}")
            
            # Validate artist exists
            ArtistValidator.validate_artist_exists(cursor, artist_id)
            
            # Get artist stats
            stats = ArtistStatisticsRepository.get_artist_detail_stats(cursor, artist_id)
            
            if not stats:
                raise ArtistNotFoundError(artist_id=artist_id)
            
            # Get status breakdown
            status_breakdown = ArtistStatisticsRepository.song_status(cursor, artist_id)
            
            # Get activity score
            activity = ArtistStatisticsRepository.get_artist_activity_score(cursor, artist_id)
            
            result = {
                "artist": stats,
                "status_breakdown": status_breakdown,
                "activity": activity,
            }
            
            return ArtistMapper.to_response(
                data=result,
                status_code=200,
                message=f"Statistics for artist {artist_id} retrieved successfully"
            )
            
        except ArtistNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting artist statistics for {artist_id}: {e}")
            raise ArtistDatabaseError(f"Failed to get artist statistics: {str(e)}")
    
    # ==========================================================
    # CHANNEL STATISTICS
    # ==========================================================
    
    @staticmethod
    def get_channel_statistics(
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Get artist statistics for a specific channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            
        Returns:
            Channel artist statistics
        """
        try:
            logger.debug(f"Getting channel artist statistics for channel {channel_id}")
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            # Get channel stats
            stats = ArtistStatisticsRepository.get_channel_statistics(cursor, channel_id)
            
            # Get artist list in channel
            artists = ArtistStatisticsRepository.get_channel_artist_list(
                cursor,
                channel_id=channel_id,
                limit=50,
            )
            
            result = {
                "channel": stats,
                "artists": artists,
                "total_artists": len(artists),
            }
            
            return ArtistMapper.to_response(
                data=result,
                status_code=200,
                message=f"Channel statistics for channel {channel_id} retrieved successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting channel statistics for {channel_id}: {e}")
            raise ArtistDatabaseError(f"Failed to get channel statistics: {str(e)}")
    
    # ==========================================================
    # ACTIVITY SCORE
    # ==========================================================
    
    @staticmethod
    def get_activity_score(
        cursor,
        artist_id: int,
    ) -> Dict[str, Any]:
        """
        Get activity score for an artist.
        
        Args:
            cursor: Database cursor
            artist_id: Artist ID
            
        Returns:
            Activity score data
        """
        try:
            logger.debug(f"Getting activity score for artist {artist_id}")
            
            # Validate artist exists
            ArtistValidator.validate_artist_exists(cursor, artist_id)
            
            # Get activity data
            activity_data = ArtistStatisticsRepository.get_artist_activity_score(
                cursor, artist_id
            )
            
            if activity_data is None:
                raise ArtistNotFoundError(artist_id=artist_id)
            
            # Get artist name
            artist = ArtistRepository.get_by_id(cursor, artist_id)
            artist_name = artist.get('name', 'Unknown') if artist else 'Unknown'
            
            # Convert to DTO
            activity_dto = ArtistMapper.from_activity_to_dto(
                activity_data, artist_name
            )
            
            return ArtistMapper.to_response(
                data=activity_dto.to_dict(),
                status_code=200,
                message="Activity score retrieved successfully"
            )
            
        except ArtistNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting activity score for {artist_id}: {e}")
            raise ArtistDatabaseError(f"Failed to get activity score: {str(e)}")
    
    # ==========================================================
    # TOP ARTISTS
    # ==========================================================
    
    @staticmethod
    def get_top_artists(
        cursor,
        channel_id: Optional[int] = None,
        limit: int = 10,
        min_songs: int = 1,
        order_by: str = "song_count",
    ) -> Dict[str, Any]:
        """
        Get top artists by various metrics.
        
        Args:
            cursor: Database cursor
            channel_id: Optional channel filter
            limit: Number of artists
            min_songs: Minimum songs
            order_by: Sort column (song_count, uploaded_songs, pending_songs)
            
        Returns:
            Top artists
        """
        try:
            logger.debug(f"Getting top {limit} artists")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            top_artists = ArtistStatisticsRepository.get_top_artists(
                cursor,
                channel_id=channel_id,
                limit=limit,
                min_songs=min_songs,
                order_by=order_by,
            )
            
            # Format with channel name
            formatted = []
            for artist in top_artists:
                artist['channel_name'] = artist.get('channel_name', 'Unknown')
                formatted.append(artist)
            
            return ArtistMapper.to_response(
                data=formatted,
                status_code=200,
                message=f"Top {len(formatted)} artists retrieved successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting top artists: {e}")
            raise ArtistDatabaseError(f"Failed to get top artists: {str(e)}")
    
    # ==========================================================
    # STATUS STATISTICS
    # ==========================================================
    
    @staticmethod
    def get_status_statistics(
        cursor,
        artist_id: Optional[int] = None,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get status statistics for artists.
        
        Args:
            cursor: Database cursor
            artist_id: Optional artist filter
            channel_id: Optional channel filter
            
        Returns:
            Status statistics
        """
        try:
            logger.debug(f"Getting status statistics for artist {artist_id}, channel {channel_id}")
            
            if artist_id:
                # Validate artist exists
                ArtistValidator.validate_artist_exists(cursor, artist_id)
                statuses = ArtistStatisticsRepository.get_status_statistics(
                    cursor, artist_id
                )
            elif channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
                statuses = ArtistStatisticsRepository.get_status_statistics(
                    cursor, channel_id
                )
            else:
                statuses =ArtistStatisticsRepository. get_status_statistics(cursor)
            
            # Format with labels
            from app.music.constants import get_status_label, get_status_color
            
            formatted_statuses = []
            for status in statuses:
                status_name = status.get('status')
                formatted_statuses.append({
                    'status': status_name,
                    'count': status.get('count', 0),
                    'percentage': status.get('percentage', 0),
                    'label': get_status_label(status_name) if status_name else None,
                    'color': get_status_color(status_name) if status_name else None,
                })
            
            return ArtistMapper.to_response(
                data=formatted_statuses,
                status_code=200,
                message="Status statistics retrieved successfully"
            )
            
        except (ArtistNotFoundError, ChannelNotFoundError) as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting status statistics: {e}")
            raise ArtistDatabaseError(f"Failed to get status statistics: {str(e)}")
    
    # ==========================================================
    # COMPARE ARTISTS
    # ==========================================================
    
    @staticmethod
    def compare_artists(
        cursor,
        artist_ids: List[int],
    ) -> Dict[str, Any]:
        """
        Compare multiple artists.
        
        Args:
            cursor: Database cursor
            artist_ids: List of artist IDs to compare
            
        Returns:
            Comparison data
        """
        try:
            if not artist_ids:
                return ArtistMapper.to_error_response(
                    error="No artist IDs provided",
                    status_code=400
                )
            
            if len(artist_ids) < 2:
                return ArtistMapper.to_error_response(
                    error="At least 2 artists required for comparison",
                    status_code=400
                )
            
            # Validate artists exist
            for artist_id in artist_ids:
                ArtistValidator.validate_artist_exists(cursor, artist_id)
            
            # Get comparison data
            comparison = ArtistStatisticsRepository.compare_artists(
                cursor, artist_ids
            )
            
            return ArtistMapper.to_response(
                data=comparison,
                status_code=200,
                message="Artist comparison retrieved successfully"
            )
            
        except ArtistNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404,
                details=e.details if hasattr(e, 'details') else None
            )
        except Exception as e:
            logger.error(f"Error comparing artists: {e}")
            raise ArtistDatabaseError(f"Failed to compare artists: {str(e)}")
    
    # ==========================================================
    # GROWTH DATA
    # ==========================================================
    
    @staticmethod
    def get_growth_data(
        cursor,
        channel_id: int,
        months: int = 12,
    ) -> Dict[str, Any]:
        """
        Get artist growth data by channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            months: Number of months
            
        Returns:
            Growth data
        """
        try:
            logger.debug(f"Getting growth data for channel {channel_id}")
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            growth_data = ArtistStatisticsRepository.get_growth_by_channel(
                cursor,
                channel_id=channel_id,
                months=months,
            )
            
            return ArtistMapper.to_response(
                data=growth_data,
                status_code=200,
                message="Growth data retrieved successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting growth data for {channel_id}: {e}")
            raise ArtistDatabaseError(f"Failed to get growth data: {str(e)}")
    
    # ==========================================================
    # DAILY ACTIVITY
    # ==========================================================
    
    @staticmethod
    def get_daily_activity(
        cursor,
        days: int = 30,
        channel_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Get daily artist activity.
        
        Args:
            cursor: Database cursor
            days: Number of days
            channel_id: Optional channel filter
            
        Returns:
            Daily activity data
        """
        try:
            logger.debug(f"Getting daily activity for last {days} days")
            
            if channel_id:
                # Validate channel exists
                if not ChannelRepository.exists(cursor, channel_id):
                    raise ChannelNotFoundError(channel_id=channel_id)
            
            daily_activity = ArtistStatisticsRepository.get_daily_activity(
                cursor,
                days=days,
                channel_id=channel_id,
            )
            
            return ArtistMapper.to_response(
                data=daily_activity,
                status_code=200,
                message="Daily activity retrieved successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error getting daily activity: {e}")
            raise ArtistDatabaseError(f"Failed to get daily activity: {str(e)}")
    
    # ==========================================================
    # EXPORT STATISTICS
    # ==========================================================
    
    @staticmethod
    def export_statistics(
        cursor,
        channel_id: int,
        include_songs: bool = True,
    ) -> Dict[str, Any]:
        """
        Export complete artist statistics for a channel.
        
        Args:
            cursor: Database cursor
            channel_id: Channel ID
            include_songs: Include song details
            
        Returns:
            Complete artist statistics
        """
        try:
            logger.debug(f"Exporting statistics for channel {channel_id}")
            
            # Validate channel exists
            if not ChannelRepository.exists(cursor, channel_id):
                raise ChannelNotFoundError(channel_id=channel_id)
            
            # Get channel info
            channel = ChannelRepository.get_by_id(cursor, channel_id)
            
            # Get artists with stats
            artists = ArtistStatisticsRepository.export_channel_artists(
                cursor,
                channel_id=channel_id,
                include_songs=include_songs,
            )
            
            # Get summary stats
            summary = ArtistStatisticsRepository.get_statistics(cursor, channel_id=channel_id)
            
            result = {
                "channel": channel,
                "summary": summary,
                "artists": artists,
                "total_artists": len(artists),
                "exported_at": datetime.now().isoformat(),
            }
            
            return ArtistMapper.to_response(
                data=result,
                status_code=200,
                message=f"Statistics for channel {channel_id} exported successfully"
            )
            
        except ChannelNotFoundError as e:
            return ArtistMapper.to_error_response(
                error=str(e),
                status_code=404
            )
        except Exception as e:
            logger.error(f"Error exporting statistics for {channel_id}: {e}")
            raise ArtistDatabaseError(f"Failed to export statistics: {str(e)}")


# ==========================================================
# EXPORT
# ==========================================================

__all__ = [
    # Dashboard
    'get_dashboard_statistics',
    
    # Artist Specific
    'get_artist_statistics',
    'get_activity_score',
    
    # Channel
    'get_channel_statistics',
    
    # Top
    'get_top_artists',
    
    # Status
    'get_status_statistics',
    
    # Compare
    'compare_artists',
    
    # Time-series
    'get_growth_data',
    'get_daily_activity',
    
    # Export
    'export_statistics',
]