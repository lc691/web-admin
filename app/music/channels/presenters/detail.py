"""
Detail Presenter

Presenter untuk halaman detail channel.
"""

from typing import Any, Dict

from app.music.services.channels.service import ChannelService
from app.music.services.channels.exceptions import ChannelNotFoundError
from app.music.channels.presenters.base import BasePresenter


class DetailPresenter(BasePresenter):
    """
    Presenter untuk halaman detail channel.
    """
    
    @classmethod
    def detail(
        cls,
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Presenter untuk halaman detail channel.
        """
        try:
            channel = ChannelService.get_by_id(
                cursor=cursor,
                channel_id=channel_id,
            )

            # =============================================
            # GET ACTIVITY SCORE
            # =============================================
            activity = None
            try:
                result = ChannelService.get_activity_score(
                    cursor=cursor,
                    channel_id=channel_id,
                )

                if isinstance(result, dict) and result.get("success"):
                    activity = result.get("data")
                else:
                    activity = result

            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error getting activity score: {e}")

            # =============================================
            # GET STATUS BREAKDOWN
            # =============================================
            status_breakdown = None
            try:
                result = ChannelService.get_status_breakdown(
                    cursor=cursor,
                    channel_id=channel_id,
                )

                if isinstance(result, dict) and result.get("success"):
                    status_breakdown = result.get("data")
                else:
                    status_breakdown = result

            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error getting status breakdown: {e}")

            # =============================================
            # GET TOP ARTISTS
            # =============================================
            top_artists = []
            try:
                result = ChannelService.get_top_artists(
                    cursor=cursor,
                    channel_id=channel_id,
                    limit=5,
                )

                if isinstance(result, dict) and result.get("success"):
                    top_artists = result.get("data", [])
                elif isinstance(result, list):
                    top_artists = result
                else:
                    top_artists = []

            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error getting top artists: {e}")

            # =============================================
            # STATUS BREAKDOWN
            # =============================================
            status_breakdown = {}
            try:
                result = ChannelService.get_status_breakdown(
                    cursor=cursor,
                    channel_id=channel_id,
                )

                if isinstance(result, dict) and result.get("success"):
                    status_breakdown = result.get("data", {})
                elif isinstance(result, dict):
                    status_breakdown = result
                else:
                    status_breakdown = {}

            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error getting status breakdown: {e}")
                status_breakdown = {}

            # =============================================
            # BUILD CONTEXT
            # =============================================
            context = {
                **cls.base(),
                "page": "detail",
                "title": channel.name,
                "subtitle": "Informasi Lengkap Channel",
                "channel": channel,
                "activity": activity,
                "status_breakdown": status_breakdown,
                "top_artists": top_artists,
                "can_edit": True,
                "can_delete": True,
            }

            context = cls.with_breadcrumb(context, [
                {
                    "label": "Dashboard",
                    "url": "/admin/dashboard",
                },
                {
                    "label": "Channels",
                    "url": "/admin/channels",
                },
                {
                    "label": channel.name,
                    "url": "#",
                    "active": True,
                },
            ])

            return context

        except ChannelNotFoundError:
            raise

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception(f"Error getting channel detail {channel_id}")
            raise