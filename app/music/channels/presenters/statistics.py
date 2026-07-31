"""
Statistics Presenter

Presenter untuk halaman statistik channel.
"""

from typing import Any, Dict

from app.music.services.channels.service import ChannelService
from app.music.channels.presenters.base import BasePresenter


class StatisticsPresenter(BasePresenter):
    """
    Presenter untuk halaman statistics channel.
    """
    
    @classmethod
    def statistics(
        cls,
        cursor,
        detailed: bool = False,
        period: str = "monthly"
    ) -> Dict[str, Any]:
        """
        Presenter untuk halaman statistics channel.
        
        Args:
            cursor: Database cursor
            detailed: Get detailed statistics
            period: Period for data (daily, weekly, monthly)
            
        Returns:
            Statistics context
        """
        try:
            # Get statistics
            result = ChannelService.get_statistics(cursor, detailed=detailed)
            stats = result.get('data', {}) if result.get('success') else {}
            
            # Get daily stats if requested
            daily_stats = None
            if detailed:
                try:
                    daily_result = ChannelService.get_daily_stats(cursor, days=30)
                    if daily_result.get('success'):
                        daily_stats = daily_result.get('data')
                except Exception as e:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(f"Error getting daily stats: {e}")
            
            # Get top channels
            top_channels = None
            try:
                top_result = ChannelService.get_top_channels(cursor, limit=10)
                if top_result.get('success'):
                    top_channels = top_result.get('data')
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error getting top channels: {e}")

            # Pastikan status_breakdown selalu dictionary
            status_breakdown = {}
            if stats and isinstance(stats, dict):
                status_breakdown = stats.get('status_breakdown', {})
            
            context = {
                **cls.base(),
                "page": "statistics",
                "title": "Channel Statistics",
                "subtitle": "Statistik dan Analisis Channel",
                "stats": stats,
                "status_breakdown": status_breakdown,
                "daily_stats": daily_stats,
                "top_channels": top_channels,
                "detailed": detailed,
                "period": period,
            }
            
            # Add breadcrumb
            context = cls.with_breadcrumb(context, [
                {"label": "Dashboard", "url": "/admin/dashboard"},
                {"label": "Channels", "url": "/admin/channels"},
                {"label": "Statistics", "url": "#", "active": True},
            ])
            
            return context
            
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error getting statistics: {e}")
            return {
                **cls.base(),
                "page": "statistics",
                "title": "Channel Statistics",
                "subtitle": "Statistik dan Analisis Channel",
                "stats": {},
                "error": str(e),
            }