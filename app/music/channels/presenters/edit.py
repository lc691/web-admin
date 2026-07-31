"""
Edit Presenter

Presenter untuk halaman edit channel.
"""

from typing import Any, Dict

from app.music.services.channels.service import ChannelService
from app.music.services.channels.exceptions import ChannelNotFoundError
from app.music.channels.presenters.base import BasePresenter


class EditPresenter(BasePresenter):
    """
    Presenter untuk halaman edit channel.
    """
    
    @classmethod
    def edit(
        cls,
        cursor,
        channel_id: int,
    ) -> Dict[str, Any]:
        """
        Presenter untuk halaman edit channel.
        """
        try:
            channel = ChannelService.get_by_id(
                cursor=cursor,
                channel_id=channel_id,
            )

            context = {
                **cls.base(),
                "page": "form",
                "mode": "edit",
                "title": "Edit Channel",
                "subtitle": f"Perbarui informasi channel: {channel.name}",
                "channel": channel,
                "is_edit": True,
                "form_action": f"/admin/channels/{channel_id}",
                "form_method": "PUT",
                "button_text": "Update Channel",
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
                    "label": f"Edit: {channel.name}",
                    "url": "#",
                    "active": True,
                },
            ])

            return context

        except ChannelNotFoundError:
            raise

        except Exception:
            import logging
            logger = logging.getLogger(__name__)
            logger.exception(f"Error editing channel {channel_id}")
            raise