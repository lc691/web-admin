"""
Index Presenter

Presenter untuk halaman daftar channel.
"""

from typing import Any, Dict, Optional

from app.music.services.channels.service import ChannelService
from app.music.channels.presenters.base import BasePresenter


class IndexPresenter(BasePresenter):
    """
    Presenter untuk halaman index/list channels.
    """
    
    @classmethod
    def index(
        cls,
        cursor = None,
        filter_params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Presenter untuk halaman index/list channels.
        
        Args:
            cursor: Database cursor (optional)
            filter_params: Filter parameters (optional)
            
        Returns:
            Context for index page
        """
        context = {
            **cls.base(),
            "page": "index",
            "title": "Channels",
            "subtitle": "Kelola akun SoundOn Channel",
            "view": "list",
        }
        
        # Add breadcrumb
        context = cls.with_breadcrumb(context, [
            {"label": "Dashboard", "url": "/admin/dashboard"},
            {"label": "Channels", "url": "/admin/channels", "active": True},
        ])
        
        # Get statistics if cursor provided
        if cursor:
            try:
                stats = ChannelService.get_statistics(cursor, detailed=False)
                if stats.get('success'):
                    context['stats'] = stats.get('data', {})
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error getting channel statistics: {e}")
                context['stats'] = {}
        
        # Add filter options
        context['filter_options'] = {
            'vermuk': [{'value': True, 'label': 'Vermuk'}, {'value': False, 'label': 'Normal'}],
            'has_artists': [{'value': True, 'label': 'With Artists'}, {'value': False, 'label': 'Without Artists'}],
            'has_songs': [{'value': True, 'label': 'With Songs'}, {'value': False, 'label': 'Without Songs'}],
        }
        
        return context