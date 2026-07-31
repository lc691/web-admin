"""
Formatters Presenter

Helper untuk formatting data channel.
"""

from typing import Any, Dict

from app.music.channels.presenters.base import BasePresenter


class FormattersPresenter(BasePresenter):
    """
    Presenter untuk formatting data channel.
    """
    
    @staticmethod
    def format_channel_for_table(channel: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format channel data for table display.
        
        Args:
            channel: Channel data
            
        Returns:
            Formatted channel for table
        """
        return {
            "id": channel.get('id'),
            "name": channel.get('name', ''),
            "email": channel.get('email', ''),
            "vermuk": channel.get('vermuk', False),
            "vermuk_badge": "Vermuk" if channel.get('vermuk') else "Normal",
            "vermuk_color": "danger" if channel.get('vermuk') else "secondary",
            "total_artists": channel.get('total_artists', 0),
            "total_songs": channel.get('total_songs', 0),
            "uploaded_songs": channel.get('uploaded_songs', 0),
            "pending_songs": channel.get('pending_songs', 0),
            "created_at": channel.get('created_at'),
            "created_at_formatted": (
                channel.get('created_at').strftime('%Y-%m-%d %H:%M')
                if channel.get('created_at')
                else '-'
            ),
            "updated_at": channel.get('updated_at'),
            "updated_at_formatted": (
                channel.get('updated_at').strftime('%Y-%m-%d %H:%M')
                if channel.get('updated_at')
                else '-'
            ),
        }
    
    @staticmethod
    def format_stats_for_display(stats: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format statistics for dashboard display.
        
        Args:
            stats: Statistics data
            
        Returns:
            Formatted statistics
        """
        return {
            "total_channels": stats.get('total_channels', 0),
            "total_vermuk": stats.get('total_vermuk', 0),
            "total_normal": stats.get('total_normal', 0),
            "total_artists": stats.get('total_artists', 0),
            "total_songs": stats.get('total_songs', 0),
            "uploaded_songs": stats.get('uploaded_songs', 0),
            "pending_songs": stats.get('pending_songs', 0),
            "takedown_songs": stats.get('takedown_songs', 0),
            "utilization_rate": stats.get('utilization_rate', 0),
            "avg_songs_per_channel": stats.get('avg_songs_per_channel', 0),
            "avg_artists_per_channel": stats.get('avg_artists_per_channel', 0),
            "status_breakdown": stats.get('status_breakdown', {}),
        }
    
    @staticmethod
    def format_activity_for_display(activity: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format activity data for display.
        
        Args:
            activity: Activity data
            
        Returns:
            Formatted activity data
        """
        if not activity:
            return {}
        
        return {
            "level": activity.get('level', 'Inactive'),
            "level_color": BasePresenter.LEVEL_COLORS.get(
                activity.get('level', 'Inactive'), 'secondary'
            ),
            "overall_score": activity.get('overall_score', 0),
            "recency_score": activity.get('recency_score', 0),
            "consistency_score": activity.get('consistency_score', 0),
            "engagement_score": activity.get('engagement_score', 0),
            "growth_score": activity.get('growth_score', 0),
            "recent_songs": activity.get('recent_songs', 0),
            "total_songs": activity.get('total_songs', 0),
            "total_artists": activity.get('total_artists', 0),
            "upload_rate": activity.get('upload_rate', 0),
            "avg_songs_per_month": activity.get('avg_songs_per_month', 0),
            "last_activity": activity.get('last_activity'),
            "last_activity_formatted": (
                activity.get('last_activity').strftime('%Y-%m-%d %H:%M')
                if activity.get('last_activity')
                else '-'
            ),
        }